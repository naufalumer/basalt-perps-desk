"""Unit tests for the signal, sizing and bind nonce. Run: python3 test_bot.py"""

import re

import bind
import bot


def series(fast_move: float, slow_move: float) -> list[float]:
    """200 hourly closes: slow drift, then the last 12h move on top."""
    closes = [100.0] * 200
    closes[-1 - 168] = 100.0 / (1.0 + slow_move) if slow_move else 100.0
    base = closes[-1 - 12]
    closes[-1] = base * (1.0 + fast_move)
    return closes


def test_flat_when_no_signal():
    assert bot.target_weight([100.0] * 200) == 0.0


def test_long_on_fast_uptrend():
    assert bot.target_weight(series(0.02, 0.0)) == bot.PER_COIN


def test_short_on_fast_downtrend():
    assert bot.target_weight(series(-0.02, 0.0)) == -bot.PER_COIN


def test_slow_veto_halves():
    assert bot.target_weight(series(0.02, -0.05)) == bot.PER_COIN / 2
    assert bot.target_weight(series(-0.02, 0.05)) == -bot.PER_COIN / 2


def test_slow_agreement_keeps_full():
    assert bot.target_weight(series(0.02, 0.05)) == bot.PER_COIN


def test_short_history_is_flat():
    assert bot.target_weight([100.0] * 50) == 0.0


def test_nonce_shape_and_stability():
    n = bind.nonce("predicted-perps-week-01", "acct", "agt_x")
    assert re.fullmatch(r"mf1:[a-z2-7]{40}", n)
    assert n == bind.nonce("predicted-perps-week-01", "acct", "agt_x")
    assert n != bind.nonce("predicted-perps-week-01", "acct", "agt_y")


if __name__ == "__main__":
    for name, fn in sorted(globals().items()):
        if name.startswith("test_"):
            fn()
            print(f"ok {name}")
    print("all tests pass")
