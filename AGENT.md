# AGENT.md

Basalt Perps Desk, an entry for make.fun predicted-perps-week-01.

- `main.py` runs in the sandbox and only copies `PREDICTED.json` to the
  output folder. It must stay stdlib-only and network-free.
- `bot.py` is the live desk: it runs on the entrant's machine against
  https://api.predicted.gg, reads prices from Hyperliquid's public candle
  API, and tags every race order `mf1.<commit8>.<n>`.
- `bind.py` writes `PREDICTED.json` from one resting BTC-USD limit order.
- `analyze.py` replays the strategy on 120 days of hourly candles and
  scores it with MPPM gamma=10, the competition metric.
- Never commit keys. The predicted.gg key comes from `CT_API_KEY` or a
  credentials file outside this repository.
- Risk limits are deliberate: 12% of equity per coin, -1.5% daily stop,
  flatten before the deadline. Do not raise gross to chase variance;
  gamma=10 punishes it.
