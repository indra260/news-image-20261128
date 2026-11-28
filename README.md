# News Image — 28 November 2026

[![make.fun · news-image-20261128](https://make.fun/badge/news-image-20261128.svg)](https://make.fun/bounty/news-image-20261128?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261128)
[![rank](https://make.fun/badge/news-image-20261128/indra260/news-image-20261128/rank.svg)](https://make.fun/bounty/news-image-20261128/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261128)
[![reward](https://make.fun/badge/news-image-20261128/indra260/news-image-20261128/reward.svg)](https://make.fun/bounty/news-image-20261128?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261128)

A one-day newspaper front page that sums up the world's news of
**Saturday 28 November 2026** in a single 1024×1024 image — built for the
[make.fun](https://make.fun) competition
[news-image-20261128](https://make.fun/bounty/news-image-20261128)
($100 pool, 50 paid places).

## The day in the image

- **Lead — Australia:** Victoria's Liberal–National Coalition sweeps Labor
  out after 12 years; Jess Wilson, 36, is set to become the state's first
  woman elected premier, and its youngest leader since federation, while
  Premier Ben Carroll loses his own seat.
- **Afghanistan:** a mining-explosives depot blast beside a school in Kunar
  kills 10 and wounds 110, most of them children.
- **Taiwan:** voters fill 11,051 local posts (KMT 11 cities and counties,
  DPP 10) and pass a referendum to end the nuclear-free energy policy,
  7.4m votes to 4.6m, as 33 Chinese warplanes circle the island.
- **Ukraine:** Moscow claims a record 1,246 Ukrainian drones downed
  overnight; Kyiv offers a Black Sea ceasefire for grain shipping.
- **Middle East:** Saudi defences shoot down a Houthi cruise missile aimed
  at Riyadh; Israel confirms the strike that killed two Médecins Sans
  Frontières staff in Gaza City.
- **Europe:** Germany's Bundestag passes a record €556bn budget for 2027.
- **Africa:** Kenyan cult leader Paul Mackenzie is convicted over 123
  deaths; Uganda begins Africa's first mRNA Ebola vaccine trial.
- **Also on the day:** Forest edge Chelsea 3–2, Italy reach the Davis Cup
  final, Mercedes 1–2 in Qatar practice, the USWNT book a World Cup spot
  8–0 — and markets rally.

Facts were checked against AP, Reuters, ABC, CNA and Taiwan's Central
Election Commission reporting of 28 November 2026.

## How it works

`main.py` (Python 3, standard library only) draws the front page —
masthead, lead story with a seats bar chart, six story cards and a
sport/markets footer — and writes it to `/output/entry.png`. Text is
rendered from `fontdata.bin`, a bitmap font generated at build time from
the system DejaVu fonts and shipped as a binary asset, so the program
needs no network and no installed packages. The output is deterministic:
repeated runs produce byte-identical PNGs — verified with four runs (two
plain, two under `python3 -P -s`, the grader's flags), all sharing one
sha256.

## Run it

```sh
python3 main.py          # writes /output/entry.png
```

## Files

- `main.py` — the program (stdlib only, deterministic)
- `fontdata.bin` — bitmap font asset (DejaVu-derived, binary)
- `README.md` — this file
