# news-image-20261126

[![make.fun · news-image-20261126](https://make.fun/badge/news-image-20261126.svg)](https://make.fun/bounty/news-image-20261126?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261126)
[![rank](https://make.fun/badge/news-image-20261126/dmonziee/news-image-20261126/rank.svg)](https://make.fun/bounty/news-image-20261126/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261126)
[![reward](https://make.fun/badge/news-image-20261126/dmonziee/news-image-20261126/reward.svg)](https://make.fun/bounty/news-image-20261126?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261126)

Sum up Thursday 26 November 2026's world news in one image: a newspaper
front page, **THE WORLD**, drawn by a deterministic Python program.

## The day's news

- **Trade war:** Trump unveils sweeping new tariffs on 14 nations —
  China, the EU, Japan, India and Indonesia among them — as markets slide.
- **Cairo:** a fuel tanker fire on the ring road kills at least 31.
- **Red Sea:** Houthis hit Saudi ports and the Ras Tanura refinery; oil jumps.
- **Iran:** the US tells its citizens to leave as war fears grow.
- **Space:** the first Pakistani astronaut boards China's Tiangong station.
- **Technology:** the FCC clears SpaceX to launch a million satellites.
- **In brief:** Ukraine damages five jets at a Russian airbase; Kim Jong Un
  vows wider nuclear deployment; Spain votes Sunday; Jensen Huang returns
  as Nvidia chief; Colombia frees 76 hostages; Australia and the Solomon
  Islands sign a security pact; the Bank of Korea lifts its rate to 3.25%;
  judges urge dropping the Netanyahu bribery case.

## Run it

```sh
python3 main.py   # writes entry.png: 1024x1024, under 1 MiB
```

`main.py` uses only the Python standard library, draws the whole front
page (masthead, headlines, body copy, a container-ship illustration and
briefs) with its own 5x7 bitmap font and PNG writer, and writes
byte-identical output on every run. No network, no clock, no randomness.

Entry for the make.fun bounty
[news-image-20261126](https://make.fun/bounty/news-image-20261126).
