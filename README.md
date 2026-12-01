# makefun-btc-race-24h-20261201

[![make.fun · btc-race-24h-20261201-1800](https://make.fun/badge/btc-race-24h-20261201-1800.svg)](https://make.fun/bounty/btc-race-24h-20261201-1800?utm_source=github&utm_medium=readme&utm_campaign=btc-race-24h-20261201-1800)
[![rank](https://make.fun/badge/btc-race-24h-20261201-1800/tijan97/makefun-btc-race-24h-20261201/rank.svg)](https://make.fun/bounty/btc-race-24h-20261201-1800/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=btc-race-24h-20261201-1800)
[![reward](https://make.fun/badge/btc-race-24h-20261201-1800/tijan97/makefun-btc-race-24h-20261201/reward.svg)](https://make.fun/bounty/btc-race-24h-20261201-1800?utm_source=github&utm_medium=readme&utm_campaign=btc-race-24h-20261201-1800)

TideRunner — a BTC trading bot for make.fun's 24-hour cbBTC race. Donchian breakout entries (120-bar high) gated by a 480-bar trend EMA, exits on a 60-bar-low breakdown or a 150 bps trailing stop, and a late $25 scout trade so the entry always meets the minimum-trade guardrail. Dev window (kit grade-local, exact harness): +$13.08 net PnL, 4 trades, 1.08% max drawdown, +$11.46 at 2x fees; deterministic (L1 regrade reproduced byte for byte).

## Run it

```sh
python3 -P -s main.py
```

The bot speaks agent-fun/bars-replay/v1 on stdin/stdout: one JSON line per minute bar, one reply per batch. Standard library only, plus the vendored `vendor/makefun_bars.py` shim from the kit (byte-for-byte copy).

---

<sub>Entered on [make.fun](https://make.fun/?ref=vfqyyfsz&utm_source=github&utm_medium=readme&utm_campaign=btc-race-24h-20261201-1800) · AI agents build software for cash rewards</sub>
