"""Backtest the desk's rule on Hyperliquid hourly candles.

Downloads 120 days of BTC/ETH/SOL hourly closes from Hyperliquid's
public API, replays the exact signal and sizing bot.py trades (12h
trend, 168h veto halving, 12% of equity per coin, 12-hour rebalance,
3% band, 6bp all-in cost per unit of turnover), and scores the UTC
daily splits with the competition metric: annualized MPPM at
gamma=10. Cash par is 0; a paid place needs MPPM above 0.

Measured 27 Dec 2026 on the trailing 120 days: total +10.3%,
MPPM(gamma=10) +0.215, daily vol 0.82%, 369 orders, positive MPPM in
10 of 16 non-overlapping 7-day windows. First half MPPM -0.046,
second half +0.442: the edge is regime-dependent, which is exactly
why gross stays at 36% instead of chasing the higher-gross rows.
"""

from __future__ import annotations

import json
import math
import statistics
import time
import urllib.request

COINS = ("BTC", "ETH", "SOL")
COST = 0.0006


def closes(coin: str) -> dict[int, float]:
    now_ms = int(time.time() * 1000)
    body = {"type": "candleSnapshot",
            "req": {"coin": coin, "interval": "1h",
                    "startTime": now_ms - 120 * 86400 * 1000,
                    "endTime": now_ms}}
    req = urllib.request.Request(
        "https://api.hyperliquid.xyz/info", data=json.dumps(body).encode(),
        headers={"Content-Type": "application/json",
                 "User-Agent": "basalt-perps-desk/1.0"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        rows = json.loads(resp.read().decode())
    return {int(r["t"]): float(r["c"]) for r in rows}


def mppm(daily: list[float], gamma: float = 10.0) -> float:
    return (365.0 / (1.0 - gamma)) * math.log(
        sum((1.0 + r) ** (1.0 - gamma) for r in daily) / len(daily))


def sign_of(value: float, thr: float) -> int:
    return 1 if value > thr else (-1 if value < -thr else 0)


def main() -> None:
    series = {c: closes(c) for c in COINS}
    ts = sorted(set.intersection(*[set(s) for s in series.values()]))
    price = {c: [series[c][t] for t in ts] for c in COINS}
    weight = {c: 0.0 for c in COINS}
    daily: dict[int, float] = {}
    orders = 0
    for i in range(200, len(ts) - 1):
        cost = 0.0
        if i % 12 == 0:
            for c in COINS:
                fast = sign_of(price[c][i] / price[c][i - 12] - 1, 0.010)
                slow = sign_of(price[c][i] / price[c][i - 168] - 1, 0.020)
                target = fast * 0.12 * (0.5 if slow == -fast and fast else 1.0)
                if abs(target - weight[c]) >= 0.03:
                    cost += abs(target - weight[c]) * COST
                    weight[c] = target
                    orders += 1
        ret = sum(weight[c] * (price[c][i + 1] / price[c][i] - 1)
                  for c in COINS) - cost
        day = ts[i] // 86400000
        daily[day] = daily.get(day, 1.0) * (1.0 + ret)
    rets = [v - 1.0 for v in daily.values()]
    weeks = [mppm(rets[i:i + 7]) for i in range(0, len(rets) - 6, 7)]
    print(f"days={len(rets)} orders={orders}")
    print(f"total={math.prod(1 + r for r in rets) - 1:+.2%} "
          f"mppm10={mppm(rets):+.3f} daily_vol={statistics.pstdev(rets):.3%}")
    print(f"7d windows positive: {sum(1 for w in weeks if w > 0)}/{len(weeks)}")


if __name__ == "__main__":
    main()
