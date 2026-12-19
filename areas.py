"""Year-by-year rating for each area of life, from kerykeion positions.
usage: python areas.py stefan 2005 2036
Each area = its houses (Placidus, natal cusps) + the natal points that stand for it.
Support: Jupiter through the area's house or making any major aspect to its points; Saturn/Uranus/
Neptune/Pluto in trine or sextile to its points. Test: Saturn through the house or in conj/square/
opposition to its points; Uranus/Neptune/Pluto in conj/square/opposition (counted separately as
'change' because modern astrology reads these as upheaval that can go either way).
Vedic: Sade Sati / Ashtama weigh on health and inner life; the Vimshottari sub-period lord supports
the areas it rules for a Virgo lagna. Samples every 10 days, averaged per year."""
import sys, json, datetime as dt
from kerykeion import AstrologicalSubjectFactory as A, EphemerisDataFactory as E

who, y0, y1 = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
p = json.load(open('people.json'))[who]
kw = dict(lng=p['lng'], lat=p['lat'], tz_str=p['tz'], online=False)
nat = A.from_birth_data(who, p['year'], p['month'], p['day'], p['hour'], p['minute'], houses_system_identifier='P', **kw)
sid = A.from_birth_data(who, p['year'], p['month'], p['day'], p['hour'], p['minute'], zodiac_type='Sidereal', sidereal_mode='LAHIRI', **kw)
H = ['first','second','third','fourth','fifth','sixth','seventh','eighth','ninth','tenth','eleventh','twelfth']
cusps = [getattr(nat, f'{h}_house').abs_pos for h in H]
def house(l):
    for i in range(12):
        x, y = cusps[i], cusps[(i + 1) % 12]
        if (l - x) % 360 < (y - x) % 360: return i + 1
P = lambda n: getattr(nat, n).abs_pos
AREAS = {
  'Love and partners':   {'houses': [7, 5], 'pts': {'DSC': P('descendant'), 'Venus': P('venus'), 'Jupiter': P('jupiter'), 'Node': P('true_north_lunar_node')}, 'dasha': ['Venus', 'Jupiter']},
  'Home and family':     {'houses': [4],    'pts': {'IC': P('imum_coeli'), 'Moon': P('moon'), 'Venus': P('venus')}, 'dasha': ['Jupiter', 'Moon']},
  'Work and reputation': {'houses': [10, 6],'pts': {'MC': P('medium_coeli'), 'Mercury': P('mercury'), 'Sun': P('sun')}, 'dasha': ['Mercury']},
  'Money':               {'houses': [2, 8], 'pts': {'Venus': P('venus'), 'Mars': P('mars'), 'Pluto': P('pluto')}, 'dasha': ['Venus', 'Moon']},
  'Body and energy':     {'houses': [1, 6], 'pts': {'ASC': P('ascendant'), 'Mars': P('mars'), 'Sun': P('sun')}, 'dasha': ['Mercury']},
  'Friends and circle':  {'houses': [11],   'pts': {'Sun': P('sun'), 'Moon': P('moon')}, 'dasha': ['Moon', 'Sun']},
  'Joy and creativity':  {'houses': [5],    'pts': {'Sun': P('sun'), 'Venus': P('venus')}, 'dasha': ['Saturn', 'Venus']},
  'Inner life':          {'houses': [12, 9],'pts': {'Moon': P('moon'), 'Neptune': P('neptune')}, 'dasha': ['Sun', 'Venus']},
}
ORB = 3.0
def asp(a, b):
    d = abs(a - b) % 360; d = min(d, 360 - d)
    for ang, kind in ((0, 'conj'), (60, 'soft'), (90, 'hard'), (120, 'soft'), (180, 'hard')):
        if abs(d - ang) <= ORB: return kind
moon_sign = int(sid.moon.abs_pos // 30)
LORDS = ['Ketu','Venus','Sun','Moon','Mars','Rahu','Jupiter','Saturn','Mercury']
YRS = {'Ketu':7,'Venus':20,'Sun':6,'Moon':10,'Mars':7,'Rahu':18,'Jupiter':16,'Saturn':19,'Mercury':17}
Y = 365.25; nak = sid.moon.abs_pos / (360 / 27); lord = int(nak) % 9; left = 1 - (nak % 1)
birth = dt.datetime(p['year'], p['month'], p['day'], p['hour'], p['minute'])
cur = birth - dt.timedelta(days=(1 - left) * YRS[LORDS[lord]] * Y); per = []
for i in range(12):
    md = LORDS[(lord + i) % 9]; mlen = YRS[md] * Y; ac = cur
    for j in range(9):
        ad = LORDS[(LORDS.index(md) + j) % 9]; alen = mlen * YRS[ad] / 120
        per.append((ac, ac + dt.timedelta(days=alen), md, ad)); ac += dt.timedelta(days=alen)
    cur += dt.timedelta(days=mlen)
def dasha(d):
    for a, b, md, ad in per:
        if a <= d < b: return md, ad
    return '', ''

acc = {}
start = dt.datetime(y0, 1, 1)
while start.year < y1:
    end = min(dt.datetime(start.year + 5, 1, 1), dt.datetime(y1, 1, 1))
    t = E(start, end, step_type='days', step=10, max_days=4000).get_ephemeris_data_as_astrological_subjects()
    v = E(start, end, step_type='days', step=10, max_days=4000, zodiac_type='Sidereal', sidereal_mode='LAHIRI').get_ephemeris_data_as_astrological_subjects()
    for s, w in zip(t, v):
        d = dt.datetime(s.year, s.month, s.day); md, ad = dasha(d)
        hs = (int(w.saturn.abs_pos // 30) - moon_sign) % 12 + 1
        for area, cfg in AREAS.items():
            sup = tst = chg = 0.0; why = []
            ju, sa = s.jupiter.abs_pos, s.saturn.abs_pos
            if house(ju) in cfg['houses'][:1]: sup += 1.5; why.append('Jupiter in house')
            elif house(ju) in cfg['houses'][1:]: sup += 0.75
            if house(sa) in cfg['houses'][:1]: tst += 1.0; why.append('Saturn in house')
            for nm, pt in cfg['pts'].items():
                k = asp(ju, pt)
                if k: sup += 2.0; why.append(f'Jupiter {k} {nm}')
                k = asp(sa, pt)
                if k == 'soft': sup += 1.0; why.append(f'Saturn soft {nm}')
                elif k: tst += 2.0; why.append(f'Saturn {k} {nm}')
                for o in ('uranus', 'neptune', 'pluto'):
                    k = asp(getattr(s, o).abs_pos, pt)
                    if k == 'soft': sup += 1.0; why.append(f'{o} soft {nm}')
                    elif k: chg += 1.5; why.append(f'{o} {k} {nm}')
            if area in ('Body and energy', 'Inner life') and hs in (12, 1, 2, 8): tst += 1.5; why.append('Sade Sati' if hs != 8 else 'Ashtama Shani')
            if md in cfg['dasha']: sup += 1.0
            if ad in cfg['dasha']: sup += 0.75
            if ad in ('Mars', 'Ketu', 'Rahu') and area in ('Body and energy', 'Inner life'): tst += 0.5
            r = acc.setdefault((d.year, area), {'sup': 0, 'tst': 0, 'chg': 0, 'n': 0, 'why': {}})
            r['sup'] += sup; r['tst'] += tst; r['chg'] += chg; r['n'] += 1
            for x in why: r['why'][x] = r['why'].get(x, 0) + 1
    start = end

out = {}
for (yr, area), r in sorted(acc.items()):
    n = r['n']
    out.setdefault(area, {})[yr] = {'sup': round(r['sup'] / n, 2), 'tst': round(r['tst'] / n, 2), 'chg': round(r['chg'] / n, 2),
                                    'why': [x for x, c in sorted(r['why'].items(), key=lambda z: -z[1]) if c >= 4][:4]}
json.dump(out, open(f'areas-{who}.json', 'w'), indent=0)
for area, yrs in out.items():
    print(f'\n== {area}')
    for yr, r in yrs.items():
        net = r['sup'] - r['tst'] - 0.5 * r['chg']
        print(f"{yr}  support {r['sup']:4.1f}  test {r['tst']:4.1f}  change {r['chg']:4.1f}  net {net:+5.1f}  {'; '.join(r['why'])}")
