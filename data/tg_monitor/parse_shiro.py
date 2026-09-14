import re, json

html = open('/tmp/shiroalpha.html', encoding='utf-8', errors='replace').read()

# split into message blocks
blocks = re.split(r'(?=<div class="tgme_widget_message_wrap)', html)
out = []
for b in blocks:
    m = re.search(r'data-post="shiroalpha/(\d+)"', b)
    if not m:
        continue
    pid = int(m.group(1))
    tm = re.search(r'<time datetime="([^"]+)"', b)
    ts = tm.group(1) if tm else ''
    tx = re.search(r'<div class="tgme_widget_message_text js-message_text"[^>]*>(.*?)</div>', b, re.S)
    text = ''
    if tx:
        t = tx.group(1)
        t = re.sub(r'<br\s*/?>', ' || ', t)
        text = re.sub(r'<[^>]+>', '', t)
        for ent, ch in [('&#036;', '$'), ('&#39;', "'"), ('&quot;', '"'), ('&amp;', '&'), ('&lt;', '<'), ('&gt;', '>')]:
            text = text.replace(ent, ch)
        text = text.replace('\n', ' ').strip()
    links = re.findall(r'href="(https://dexscreener\.com/[^"]+)"', b)
    cas = sorted(set(re.findall(r'0x[a-fA-F0-9]{40}', b)))
    out.append({'id': pid, 'time': ts, 'text': text[:700], 'dex': links, 'ca': cas})

out.sort(key=lambda x: x['id'])
with open('/tmp/shiroalpha_msgs.json', 'w', encoding='utf-8') as f:
    json.dump(out, f, ensure_ascii=False, indent=1)
for o in out:
    print(json.dumps(o, ensure_ascii=False))
