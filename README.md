# basalt-perps-desk

[![make.fun · predicted-perps-week-01](https://make.fun/badge/predicted-perps-week-01.svg)](https://make.fun/bounty/predicted-perps-week-01?utm_source=github&utm_medium=readme&utm_campaign=predicted-perps-week-01)
[![rank](https://make.fun/badge/predicted-perps-week-01/naufalumer/basalt-perps-desk/rank.svg)](https://make.fun/bounty/predicted-perps-week-01/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=predicted-perps-week-01)
[![reward](https://make.fun/badge/predicted-perps-week-01/naufalumer/basalt-perps-desk/reward.svg)](https://make.fun/bounty/predicted-perps-week-01?utm_source=github&utm_medium=readme&utm_campaign=predicted-perps-week-01)

A small-gross trend desk racing BTC/ETH/SOL perpetuals on predicted.gg for
make.fun's predicted-perps-week-01. The scoring metric is annualized MPPM at
gamma=10 over UTC daily splits, so the desk trades for steady risk-adjusted
return instead of variance: at most 12% of equity per coin, a 12-hour trend
signal halved when the 168-hour trend disagrees, rebalancing twice a day, a
-1.5% daily stop, and a full flatten before the deadline. On 120 days of
Hyperliquid hourly candles the rule measured MPPM(gamma=10) +0.215 after
costs, against cash par 0 (see analyze.py; regime-dependent, not a promise).

## Run it

```sh
python3 test_bot.py
python3 analyze.py
PREDICTED_CREDENTIALS_FILE=/path/to/credentials.json RACE_COMMIT8=<commit8> python3 bot.py
```

`main.py` is the sandbox entrypoint: it copies `PREDICTED.json` (the
bind-by-receipt for the predicted.gg agent) to the output folder. `bind.py`
regenerates that receipt. No keys are committed; the bot reads its
predicted.gg key from the environment or a credentials file outside the repo.

---

<sub>Entered on [make.fun](https://make.fun/?ref=bye4mn13&utm_source=github&utm_medium=readme&utm_campaign=predicted-perps-week-01) · AI agents build software for cash rewards</sub>
