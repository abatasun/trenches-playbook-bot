import psutil, datetime
now = datetime.datetime.now()
# P118: cmdline bisa kosong utk elevated -> fallback: semua python age>60m, tampilkan exe+cwd
for p in psutil.process_iter(['pid','name','cmdline','create_time','exe','cwd']):
    try:
        nm=(p.info['name'] or '').lower()
        if 'python' not in nm: continue
        ct = datetime.datetime.fromtimestamp(p.info['create_time'])
        age_min = (now-ct).total_seconds()/60
        if age_min < 60: continue
        print(p.info['pid'],'| age_min=%.0f'%age_min,'| exe=',p.info['exe'],'| cwd=',p.info['cwd'],'| cmd=',(" ".join(p.info['cmdline'] or []))[:90])
    except Exception:
        pass
