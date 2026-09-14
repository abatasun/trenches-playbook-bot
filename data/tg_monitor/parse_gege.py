import re, json, os, html

REP = r'C:\Users\akunp\.cursor\projects\empty-window\trenches-playbook-bot'
H = os.path.join(os.environ['LOCALAPPDATA'], 'Temp', 'gg.html')
CACHE = os.path.join(REP, 'data', 'tg_monitor', 'seen_gegemage.json')

h = open(H, encoding='utf-8').read()

# split per message; anchor post id even when the text div is absent
parts = re.split(r'data-post="gegemage/(\d+)"', h)[1:]
posts = []
for i in range(0, len(parts), 2):
    pid = int(parts[i]); body = parts[i+1]
    m = re.search(r'class="tgme_widget_message_text js-message_text"[^>]*>([\s\S]*?)</div>', body)
    if not m:
        m = re.search(r'class="tgme_widget_message_text(?:" [^>]*)?"[^>]*>([\s\S]*?)</div>', body)
    t = m.group(1) if m else ''
    t = re.sub(r'<br\s*/?>', '\n', t)
    t = re.sub(r'<a [^>]*href="([^"]+)"[^>]*>', r' \1 ', t)
    t = re.sub(r'<[^>]+>', ' ', t)
    t = html.unescape(t)
    t = re.sub(r'[ \t]+', ' ', t).strip()
    posts.append([pid, t])

# dedupe within page (reposts embed nested data-post of the original)
best = {}
for pid, t in posts:
    if pid not in best or len(t) > len(best[pid]):
        best[pid] = t
posts = sorted(best.items())

cache = json.load(open(CACHE))
seen = set(cache['ids'])

new = []
for pid, t in posts:
    if pid not in seen:
        seen.add(pid)
        new.append([pid, t])

# NEVER append on a parse failure (0 parsed posts) — cache must only grow on real new posts
if posts:
    all_ids = sorted(seen)[-200:]
    json.dump({'ids': all_ids}, open(CACHE, 'w'))
    print('cache updated:', len(all_ids), 'ids')
else:
    print('PARSE FAILED - cache NOT touched')

print('parsed posts:', [p for p, _ in posts])
print('new posts:', [n for n, _ in new])
for pid, t in new:
    print('====', pid)
    print(t[:400])
