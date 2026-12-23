import json, re, sys, datetime
d = json.load(open(sys.argv[1])); md = d['markdown']
print(md[:300])
year = int(sys.argv[3]); ev = []; cur = None; pend = None
for line in md.splitlines():
    m = re.match(r'### \w+ (\d+) (\w+)', line)
    if m:
        mon = datetime.datetime.strptime(m.group(2), '%b').month
        y = year if not ev or mon >= ev[-1][0].month or ev[-1][0].month < 12 else year + 1
        if ev and ev[-1][0].month == 12 and mon == 1: y = ev[-1][0].year + 1
        elif ev: y = ev[-1][0].year
        cur = datetime.date(y, mon, int(m.group(1))); continue
    m = re.match(r'\| (High|Low) \| (\d+):(\d+) (am|pm) \|', line)
    if m:
        h = int(m.group(2)) % 12 + (12 if m.group(4) == 'pm' else 0)
        pend = (m.group(1), datetime.datetime(cur.year, cur.month, cur.day, h, int(m.group(3)))); continue
    m = re.match(r'\| (-?[\d.]+) m \|', line)
    if m and pend:
        ev.append((pend[1], float(m.group(1)), pend[0])); pend = None
print(len(ev), ev[0], ev[-1])
json.dump([(e[0].isoformat(), e[1], e[2]) for e in ev], open(sys.argv[2], 'w'))
