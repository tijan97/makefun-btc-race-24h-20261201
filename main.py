"""TideRunner: a BTC trading bot for make.fun's bars-replay/v1 race.

Strategy (long only, one asset CBBTC, $1,000 paper USDC):
  - Donchian breakout entry: buy the full cash when the latest close breaks
    above the highest high of the previous 120 one-minute bars, but only while
    the long-term trend agrees (close above its 480-bar exponential moving
    average). The slow filter keeps the bot in cash through sustained
    downtrends, where every breakout is a trap.
  - Exits: sell everything when the close breaks below the lowest low of the
    previous 60 bars, or when it falls 150 bps under the peak close held
    since entry (trailing stop). After an exit, wait 60 bars before re-entering.
  - Late scout: if the bot has still made no trade by bar 1320 (two hours
    before the window ends), it buys $25 of CBBTC, so the entry meets the
    race's minimum-trade guardrail even in a window where the trend filter
    never fires. The scout rides the same exit rules as any position (and
    the replay's final flatten closes it if it is still held), so it risks
    only a few cents and can even catch a late trend.

Every decision uses only bars the harness has already sent (causal). No clock,
no environment, no randomness: two runs on the same data answer identically.
Orders fill at the next bar's open, so the bot never trades on a price it has
not seen yet; max_slippage_bps 100 (1%) bounds each fill against the latest
close the bot was sent.
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "vendor"))
import makefun_bars

SYMBOL = "CBBTC"
HI_N = 120          # breakout lookback (bars)
LO_N = 60           # breakdown lookback (bars)
FILTER_N = 480      # long-term trend EMA length (bars)
TRAIL_BPS = 150     # trailing stop under the peak close, in bps
COOLDOWN = 60       # bars to wait after an exit before re-entering
PROBE_BAR = 1320    # bar by which to take the scout trade if still flat
PROBE_USDC = 25_000_000  # $25 in micro-USDC
MAX_SLIPPAGE_BPS = 100


class TideRunner:
    def __init__(self):
        self.closes = []
        self.highs = []
        self.lows = []
        self.ema_filter = None
        self.peak = None
        self.cool_until = -1
        self.ever_traded = False

    def _ema_step(self, close):
        k = 2.0 / (FILTER_N + 1)
        if self.ema_filter is None:
            self.ema_filter = float(close)
        else:
            self.ema_filter = close * k + self.ema_filter * (1.0 - k)
        return self.ema_filter

    def on_batch(self, state, batch):
        # Learn whether any earlier order filled (fills arrive in this batch).
        for fill in batch.get("fills", []):
            if fill.get("status") == "filled":
                self.ever_traded = True

        if state.warming_up:
            return []

        bar = state.latest.get(SYMBOL)
        if bar is None:
            return []
        close = int(bar["c"])
        high = int(bar["h"])
        low = int(bar["l"])
        self.closes.append(close)
        self.highs.append(high)
        self.lows.append(low)
        k = state.seq
        ema = self._ema_step(close)

        holding = state.positions.get(SYMBOL)
        qty = holding.qty if holding is not None else 0

        if qty > 0:
            if self.peak is None or close > self.peak:
                self.peak = close
            breakdown = len(self.lows) > LO_N and close < min(self.lows[-LO_N - 1:-1])
            trail_hit = self.peak is not None and close * 10000 < self.peak * (10000 - TRAIL_BPS)
            if breakdown or trail_hit:
                self.peak = None
                self.cool_until = k + COOLDOWN
                return [{"side": "sell", "symbol": SYMBOL, "qty": qty,
                         "max_slippage_bps": MAX_SLIPPAGE_BPS}]
            return []

        # Flat: look for an entry.
        if k < self.cool_until:
            return []
        if len(self.closes) > HI_N:
            breakout = close > max(self.highs[-HI_N - 1:-1])
            trend_ok = len(self.closes) > FILTER_N and close > ema
            if breakout and trend_ok:
                spend = min(state.cash, state.weight_room(SYMBOL))
                if spend >= 1_000_000:
                    self.peak = close
                    return [{"side": "buy", "symbol": SYMBOL,
                             "notional_quote_units": spend,
                             "max_slippage_bps": MAX_SLIPPAGE_BPS}]
        # Late scout: stay eligible for the minimum-trade guardrail.
        if not self.ever_traded and k >= PROBE_BAR:
            spend = min(PROBE_USDC, state.cash)
            if spend >= 1_000_000:
                self.peak = close
                return [{"side": "buy", "symbol": SYMBOL,
                         "notional_quote_units": spend,
                         "max_slippage_bps": MAX_SLIPPAGE_BPS}]
        return []


def main():
    bot = TideRunner()
    makefun_bars.run(bot.on_batch)


if __name__ == "__main__":
    main()
