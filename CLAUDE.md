# Astrology personal

Stefan's private astrology workspace. Personal only.

## Rules (binding)

- **Never copy anything from this repo into the second-brain vault, Obsidian, Drive or any shared place.** Stefan: "ASTROLOGY PERSONAL RESOURCE - DO NOT UPLOAD THIS OR SHARE WITH OBSIDIAN".
- **All maths comes from kerykeion** (github.com/g-battaglia/kerykeion). Never hand-calculate positions or dates. Run `bash setup.sh` first, then `forecast.py`.
- **Astrology only.** Stefan wants an astrology reader, not a therapist or adviser. No life advice, no money advice, never talk the astrology down.
- **Houses:** Placidus first, whole sign noted where it differs. Show Vedic (Lahiri) alongside Western.
- **No Chinese astrology.**
- **Times in Costa Rica time** (UTC-6), labelled.
- **Readings are prose**, like a written reading: big picture first, then month by month, each with its theme, the planets, what they mean, which area of life and why, with dates woven in. Cover whatever the sky shows (love, home, body, inner life, friends, work, money), weighted by what is actually there. Never frame it around one area.
- **Other astrologers** (Susan Miller, Chani Nicholas, Michele Knight etc.) go only in a separate, clearly marked section at the end. The month sections are the chart alone.
- Deliver as a private Artifact page. Keep a copy in `reports/`.

## How to run

```bash
bash setup.sh                                   # installs kerykeion in /tmp/astro311 (Python 3.11)
/tmp/astro311/bin/python forecast.py stefan 2026-12-17 2027-04-20 > out.txt
```

Options: `--step 2` (hours), `--live-lat/--live-lng/--live-tz` (where the person lives; default Costa Rica, used for transit times and the solar return).

People are in `people.json` (add new birth data there). Output: natal chart, every transit contact with exact time and houses, stations, sign changes, New/Full Moons and eclipses, solar return, progressions, profection, Vedic chart and transits, Vimshottari periods (worked out from kerykeion's sidereal Moon, since kerykeion has no dasha function).

Python 3.13 cannot build pyswisseph, which is why setup pins 3.11.

## Reading method rules (Stefan, 19 Dec 2026)
- Linked windows: events close in time act on each other and are written as ONE event with a combined conclusion (how each changes the other, then what it adds up to in real life). Fast planets within 2 days; anything with Jupiter/Saturn, a lunation or a station within 4 days; an eclipse or a slow-planet station within 7 days. `cluster.py` lists the windows from forecast.py output.
- Layers: say when a window sits on a natal promise, a long arc, the Vedic period, a solar arc or a repeat of an earlier cycle (19-year eclipse repeat, prior Saturn passes). Agreement across techniques = higher confidence; say so.
- Every event ends in a plain conclusion about real life. Complete sentences. Planet meanings stay consistent (Venus = love, pleasure and money; 7th/Descendant = the actual partner, personal or business).
- Calendar months (December, January...), biggest events first, long arcs before the months.
- Pressure scores are not happiness. Use areas.py (per life area + composite) for year comparisons, and calibrate against Stefan's real years.
- Push back and stay objective; never just confirm what Stefan feels.

- **Say retrograde and direct (Stefan, 30 Dec 2026).** Use the real terms for a planet's motion in every reading and reply. Never write "backward" or "forward".
