"""Tests for decimal conversion and cached rates."""

import json
from decimal import Decimal

from main import convert, get_rates


def test_conversion_uses_decimal_rounding():
    """Conversion avoids binary floating-point representation errors."""
    assert convert("10.00", "1.234") == Decimal("12.34")


def test_rates_fall_back_to_matching_base_cache(tmp_path, monkeypatch):
    """Network failure uses a valid cached rate table for the requested base."""
    cache = tmp_path / "rates.json"
    cache.write_text(
        json.dumps({"base": "USD", "rates": {"EUR": "0.9"}}), encoding="utf-8"
    )

    def offline(*args, **kwargs):
        raise OSError("offline")

    monkeypatch.setattr("main.urlopen", offline)

    assert get_rates("usd", cache) == {"EUR": "0.9"}
