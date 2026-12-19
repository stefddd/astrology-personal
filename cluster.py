"""Group forecast events into linked windows (Stefan's rule, 19 Dec 2026).
usage: python forecast.py stefan START END > out.txt; python cluster.py out.txt
Events close in time act on each other and are read as ONE event with a combined conclusion:
  fast planets only (Sun, Moon, Mercury, Venus, Mars)          -> linked within 2 days
  Jupiter or Saturn involved, a New/Full Moon, or any station    -> linked within 4 days
  an eclipse, or a Jupiter/Saturn/Uranus/Neptune/Pluto station    -> linked within 7 days
Each window lists the natal points hit more than once (repeated points = the window's theme)."""
import sys, re, datetime as dt

ev = []
sec = None
for line in open(sys.argv[1]):
    s = line.strip()
    if s.startswith('TRANSIT CONTACTS'): sec = 'c'; continue
    if s.startswith('STATIONS'): sec = 's'; continue
    if s.startswith('SIGN CHANGES'): sec = 'x'; continue
    if s.startswith('NEW AND FULL'): sec = 'l'; continue
    if s.startswith('SOLAR RETURN') or s.startswith('PROGRESSED') or s.startswith('VEDIC'): sec = None; continue
    m = re.match(r'~?(\d{4}-\d{2}-\d{2} \d{2}:\d{2})\s+(.*)', s)
    if not (m and sec): continue
    when = dt.datetime.strptime(m.group(1), '%Y-%m-%d %H:%M'); txt = m.group(2)
    if sec == 'c':
        tp = txt.split()[0]; pt = txt.split()[3]
        w = 4 if tp in ('jupiter', 'saturn') else (7 if tp in ('uranus', 'neptune', 'pluto') else 2)
        ev.append((when, w, txt.split('  orb')[0], pt))
    elif sec == 's':
        tp = txt.split()[0]
        ev.append((when, 7 if tp in ('jupiter','saturn','uranus','neptune','pluto') else 4, 'STATION ' + txt, None))
    elif sec == 'l':
        ev.append((when, 7 if 'ECLIPSE' in txt else 4, txt, None))
    elif sec == 'x' and txt.split()[0] in ('sun', 'mars', 'jupiter', 'saturn'):
        ev.append((when, 2, 'INGRESS ' + txt, None))
ev.sort()
# Anchors (slow contacts, stations, lunations, eclipses, returns) set a window of +/- their weight in days.
# Overlapping anchor windows merge. Fast contacts inside a window become its layers; the rest are
# chained with the 2-day rule. Same natal point hit more than once = the window's theme.
isanchor = lambda e: e[1] >= 4 or e[2].startswith(('venus conj natal venus', 'sun conj natal sun', 'mercury conj natal mercury'))
spans = sorted([[e[0] - dt.timedelta(days=e[1]), e[0] + dt.timedelta(days=e[1])] for e in ev if isanchor(e)])
merged = []
for a, b in spans:
    if merged and a <= merged[-1][1]: merged[-1][1] = max(merged[-1][1], b)
    else: merged.append([a, b])
wins = [[e for e in ev if a <= e[0] <= b] for a, b in merged]
rest = [e for e in ev if not any(a <= e[0] <= b for a, b in merged)]
cur = []
for e in rest:
    if cur and (e[0] - cur[-1][0]).total_seconds() / 86400 <= 2: cur.append(e)
    else:
        if cur: wins.append(cur)
        cur = [e]
if cur: wins.append(cur)
wins = sorted([w for w in wins if w], key=lambda w: w[0][0])
for w in wins:
    pts = {}
    for e in w:
        if e[3]: pts[e[3]] = pts.get(e[3], 0) + 1
    rep = [p for p, c in pts.items() if c > 1]
    anc = [e[2] for e in w if isanchor(e)]
    print(f"\n{'WINDOW' if anc else 'fast cluster'}: {w[0][0]:%d %b} to {w[-1][0]:%d %b}" + (f"   repeated: {', '.join(rep)}" if rep else ''))
    for e in w: print(f"   {'*' if isanchor(e) else ' '} {e[0]:%d %b %H:%M}  {e[2]}")
