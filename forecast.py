"""Full forecast data for one person over a date range, all maths by kerykeion.

Usage:
  /tmp/astro311/bin/python forecast.py stefan 2026-12-17 2027-04-20 > out.txt
  options: --step 2 (hours between samples), --live-lat 9.93 --live-lng -84.09 --live-tz America/Costa_Rica

Prints: natal chart (Placidus + whole sign), every transit contact with its exact
local time, retrograde stations, sign changes, New/Full Moons and eclipses, the next
solar return cast where the person lives, secondary progressions, the Vedic chart
(Lahiri), Vedic transits from Moon and lagna, and Vimshottari periods.
"""
import argparse, datetime as dt, json, pathlib
from kerykeion import AstrologicalSubjectFactory as A, EphemerisDataFactory as E, PlanetaryReturnFactory as P

ap = argparse.ArgumentParser()
ap.add_argument("person"); ap.add_argument("start"); ap.add_argument("end")
ap.add_argument("--step", type=int, default=2)
ap.add_argument("--live-lat", type=float, default=9.93)
ap.add_argument("--live-lng", type=float, default=-84.09)
ap.add_argument("--live-tz", default="America/Costa_Rica")
a = ap.parse_args()
p = json.load(open(pathlib.Path(__file__).with_name("people.json")))[a.person]

PTS = ['Sun','Moon','Mercury','Venus','Mars','Jupiter','Saturn','Uranus','Neptune','Pluto',
       'True_North_Lunar_Node','Chiron','Ascendant','Medium_Coeli','Descendant','Imum_Coeli']
nat = A.from_birth_data(p["name"], p["year"], p["month"], p["day"], p["hour"], p["minute"],
                        lng=p["lng"], lat=p["lat"], tz_str=p["tz"], online=False,
                        houses_system_identifier="P", active_points=PTS)
g = lambda s, n: getattr(s, n.lower(), None)
NP = [n.lower() for n in PTS]
natpos = {n: g(nat, n).abs_pos for n in NP if g(nat, n)}
HN = ['first','second','third','fourth','fifth','sixth','seventh','eighth','ninth','tenth','eleventh','twelfth']
cusps = [getattr(nat, h + "_house").abs_pos for h in HN]
def house(l, c=cusps):
    for i in range(12):
        x, y = c[i], c[(i + 1) % 12]
        if (l - x) % 360 < (y - x) % 360: return i + 1
asc_sign = int(natpos['ascendant'] // 30)
ws = lambda l: (int(l // 30) - asc_sign) % 12 + 1

print(f"NATAL {p['name']} (kerykeion, Placidus; WS = whole sign)")
for n in NP:
    q = g(nat, n)
    if q: print(f"  {n:24s} {q.sign} {q.position:6.2f}  P{house(q.abs_pos)} WS{ws(q.abs_pos)}{' R' if getattr(q,'retrograde',False) else ''}")
print("  cusps:", [round(c, 2) for c in cusps])

s0 = dt.datetime.fromisoformat(a.start); s1 = dt.datetime.fromisoformat(a.end)
subs = E(s0, s1, step_type='hours', step=a.step, lat=a.live_lat, lng=a.live_lng,
         tz_str=a.live_tz, max_hours=20000).get_ephemeris_data_as_astrological_subjects()
t = lambda s: s.iso_formatted_local_datetime[:16].replace('T', ' ')
TP = ['sun','mercury','venus','mars','jupiter','saturn','uranus','neptune','pluto','true_north_lunar_node']
ASP = [(0,'conj'),(180,'opp'),(90,'sq'),(120,'tri'),(60,'sext')]
sep = lambda x, y, ang: abs(abs((x - y + 180) % 360 - 180) - ang)

out = []
for tp in TP:
    for nn, nl in natpos.items():
        for ang, an in ASP:
            if an == 'sext' and tp in ('sun','mercury','venus'): continue
            seq = [sep(g(s, tp).abs_pos, nl, ang) for s in subs]
            lim = 1.0 if tp in ('sun','mercury','venus','mars') else 0.6
            for i in range(1, len(seq) - 1):
                if seq[i] <= seq[i-1] and seq[i] < seq[i+1] and seq[i] < lim:
                    s = subs[i]; l = g(s, tp).abs_pos
                    out.append((s.julian_day, f"{t(s)}  {tp} {an} natal {nn}  orb {seq[i]:.2f}  "
                                f"t-house P{house(l)}/WS{ws(l)}  n-house P{house(nl)}/WS{ws(nl)}"
                                f"{' R' if g(s,tp).retrograde else ''}"))
print(f"\nTRANSIT CONTACTS ({a.live_tz} time, {a.step}h steps)")
for _, x in sorted(out): print(" ", x)

print("\nSTATIONS")
for tp in ['mercury','venus','mars','jupiter','saturn','uranus','neptune','pluto']:
    for i in range(1, len(subs)):
        x, y = g(subs[i-1], tp).retrograde, g(subs[i], tp).retrograde
        if x != y:
            q = g(subs[i], tp)
            print(f"  {t(subs[i])} {tp} {'R' if y else 'D'} at {q.sign} {q.position:.2f} P{house(q.abs_pos)}/WS{ws(q.abs_pos)}")

print("\nSIGN CHANGES")
for tp in ['sun','mercury','venus','mars','jupiter','saturn','uranus','neptune','true_north_lunar_node']:
    for i in range(1, len(subs)):
        if g(subs[i-1], tp).sign != g(subs[i], tp).sign:
            q = g(subs[i], tp)
            print(f"  {t(subs[i])} {tp} -> {q.sign}  P{house(q.abs_pos)}/WS{ws(q.abs_pos)}")

print("\nNEW AND FULL MOONS (sun-node under ~17 deg = eclipse season)")
el = lambda s: (s.moon.abs_pos - s.sun.abs_pos) % 360
for i in range(1, len(subs)):
    e0, e1 = el(subs[i-1]), el(subs[i])
    for target, nm in [(0,'NEW'),(180,'FULL')]:
        if (e0 - target) % 360 > 300 and (e1 - target) % 360 < 60:
            s = subs[i]; m = s.moon; nd = s.true_north_lunar_node.abs_pos
            dn = min(abs((s.sun.abs_pos - nd + 180) % 360 - 180), abs((s.sun.abs_pos - nd) % 360 - 180))
            print(f"  ~{t(s)} {nm} Moon {m.sign} {m.position:.2f} P{house(m.abs_pos)}/WS{ws(m.abs_pos)}  sun-node {dn:.1f}{' ECLIPSE' if dn < 17 else ''}")

sr = P(nat, lng=a.live_lng, lat=a.live_lat, tz_str=a.live_tz, online=False).next_return_from_date(s0.year, s0.month, s0.day, return_type='Solar')
src = [getattr(sr, h + "_house").abs_pos for h in HN]
print(f"\nSOLAR RETURN {sr.iso_formatted_local_datetime}  ASC {sr.first_house.sign} {sr.first_house.position:.2f}  MC {sr.tenth_house.sign} {sr.tenth_house.position:.2f}")
for n in TP + ['moon']:
    q = g(sr, n); print(f"  {n} {q.sign} {q.position:.2f} SR-house {house(q.abs_pos, src)}")

birth = dt.datetime(p["year"], p["month"], p["day"], p["hour"], p["minute"])
for d in [s0, s0 + (s1 - s0) / 2, s1]:
    age = (d - birth).days / 365.2422
    pt = birth + dt.timedelta(days=age)
    pr = A.from_birth_data("prog", pt.year, pt.month, pt.day, pt.hour, pt.minute, lng=p["lng"], lat=p["lat"], tz_str=p["tz"], online=False)
    print(f"\nPROGRESSED {d.date()}: Sun {pr.sun.sign} {pr.sun.position:.2f}, Moon {pr.moon.sign} {pr.moon.position:.2f} (P{house(pr.moon.abs_pos)}), phase {(pr.moon.abs_pos - pr.sun.abs_pos) % 360:.1f}")

print(f"\nPROFECTION age {int((s0 - birth).days / 365.2422)}: house {int((s0 - birth).days / 365.2422) % 12 + 1} (whole sign)")

sd = A.from_birth_data("v", p["year"], p["month"], p["day"], p["hour"], p["minute"], lng=p["lng"], lat=p["lat"], tz_str=p["tz"],
                       online=False, zodiac_type='Sidereal', sidereal_mode='LAHIRI', houses_system_identifier='W')
lag = int(sd.first_house.abs_pos // 30); mo = int(sd.moon.abs_pos // 30)
print("\nVEDIC (Lahiri, whole sign)")
asc = getattr(sd, "ascendant", None) or sd.first_house
print(f"  lagna {asc.sign} {asc.position:.2f}")
for n in ['sun','moon','mercury','venus','mars','jupiter','saturn','true_north_lunar_node']:
    q = g(sd, n); print(f"  {n} {q.sign} {q.position:.2f} house {(int(q.abs_pos // 30) - lag) % 12 + 1}")
for d in [s0, s0 + (s1 - s0) / 2, s1]:
    s = A.from_birth_data("x", d.year, d.month, d.day, 12, 0, lng=a.live_lng, lat=a.live_lat, tz_str=a.live_tz,
                          online=False, zodiac_type='Sidereal', sidereal_mode='LAHIRI')
    f = lambda q: f"{q.sign} {q.position:.1f} ({(int(q.abs_pos//30)-mo)%12+1} from Moon, {(int(q.abs_pos//30)-lag)%12+1} from lagna)"
    print(f"  transit {d.date()}: Saturn {f(s.saturn)}; Jupiter {f(s.jupiter)}; Rahu {f(s.true_north_lunar_node)}")

# Vimshottari periods from kerykeion's sidereal Moon (kerykeion has no dasha function)
LORDS = ['Ketu','Venus','Sun','Moon','Mars','Rahu','Jupiter','Saturn','Mercury']
YRS = dict(Ketu=7, Venus=20, Sun=6, Moon=10, Mars=7, Rahu=18, Jupiter=16, Saturn=19, Mercury=17)
nak = 360 / 27; m = sd.moon.abs_pos; k = int(m // nak); lord = k % 9
left = 1 - (m % nak) / nak
Y = 365.2425
cur = birth - dt.timedelta(days=(1 - left) * YRS[LORDS[lord]] * Y)
print("\nVIMSHOTTARI (maha / antar / pratyantar active between start and end)")
for i in range(9):
    md = LORDS[(lord + i) % 9]; mlen = YRS[md] * Y; mend = cur + dt.timedelta(days=mlen)
    if mend > s0 and cur < s1 + dt.timedelta(days=3 * 365):
        print(f"  MAHA {md}: {cur.date()} to {mend.date()}")
        ac = cur
        for j in range(9):
            ad = LORDS[(LORDS.index(md) + j) % 9]; alen = mlen * YRS[ad] / 120; aend = ac + dt.timedelta(days=alen)
            if aend > s0 - dt.timedelta(days=200) and ac < s1 + dt.timedelta(days=200):
                print(f"    antar {ad}: {ac.date()} to {aend.date()}")
                pc = ac
                for kk in range(9):
                    pd = LORDS[(LORDS.index(ad) + kk) % 9]; plen = alen * YRS[pd] / 120; pend = pc + dt.timedelta(days=plen)
                    if pend > s0 and pc < s1: print(f"      pratyantar {pd}: {pc.date()} to {pend.date()}")
                    pc = pend
            ac = aend
    cur = mend
