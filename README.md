# 28 November 2026 — The World in One Image

[![make.fun](https://make.fun/badge/news-image-20261128.svg)](https://make.fun/bounty/news-image-20261128)
[![rank](https://make.fun/badge/news-image-20261128/akbare12/news-28-b191-numbers/rank.svg)](https://make.fun/bounty/news-image-20261128)
[![reward](https://make.fun/badge/news-image-20261128/akbare12/news-28-b191-numbers/reward.svg)](https://make.fun/bounty/news-image-20261128)

Entry for the make.fun bounty
[news-image-20261128](https://make.fun/bounty/news-image-20261128):
sum up Saturday 28 November 2026's world news in one 1024×1024 image.

## The day

Three stories lead: a blast beside a school in Kunar, Afghanistan
(10 dead, 110 hurt — most of the wounded children); Taiwan's nine-in-one
local elections (KMT 11 seats, DPP 10, IND 1; Chiang Wan-an keeps Taipei
with 53.72%; nuclear referendum Yes 61.99%); and a military air strike
on a wedding in Moe Bye, Myanmar (at least 21 dead, five of them children).

Below them: a six-number strip directly under the headline (1,246 drones
Russia *says* it downed, 110 hurt in Kunar, a record $13.1bn of US Black
Friday online sales, an 18–3 ITLOS vote, 12 years of Labor rule ending
in Victoria, 53.7% in Taipei), ten numbered cards (scenes 4–13, including the Russia drone
claim spread across cards 4–6, Netanyahu's rotation offer to Eisenkot,
and Algeria's local elections), a world map with pins 1–13, a numbered
ALSO list (stories 14–44), a UTC time strip with seven exact times
(05:30 Kunar, 06:30 Marsa Virgo, 13:15 Kamchatka, 13:30 Macy's,
16:21 Taiwan final count, 17:30 LA quake, 22:13 Palmeiras), and a
DATE CHECK that names the stories deliberately left out — and the ones
not yet happened.

Every card carries a status pill — DONE, CONFIRMED, REPORTED or SAID —
explained by the HOW SURE legend at the foot of the image. "1,246 drones"
is SAID: a claim by one side, not a verified count.

## How it is built

- `gen.py` renders `entry.png` (1024×1024) with Pillow at build time.
  It also measures every text block against its box (`--check`) and
  fails on overflow, so no text is ever clipped or smeared.
- `main.py` is the entry program the grader runs. Standard library only:
  it copies the committed `entry.png` to
  `$MAKEFUN_OUTPUT_DIR/entry.png`, verifies the copy byte-for-byte, and
  leaves it world-readable (mode 0644).

## Run it

```sh
python3 gen.py entry.png --check   # render + overflow check
python3 main.py                    # copy entry.png to out/entry.png
```

Sources: AP, Reuters, RFE/RL, MSF, ITLOS, Adobe Analytics.
All times UTC. Saturday 28 November 2026.
