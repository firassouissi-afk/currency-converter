"""Convert amounts using cached live exchange rates."""

from __future__ import annotations

import argparse
import json
from decimal import Decimal, InvalidOperation
from pathlib import Path
from urllib.error import URLError
from urllib.request import urlopen


class RateError(ValueError):
    """Raised when a rate cannot be fetched or found."""


def convert(amount: str, rate: str) -> Decimal:
    """Multiply a decimal amount by a decimal exchange rate."""
    try:
        value = Decimal(amount)
        exchange_rate = Decimal(rate)
    except InvalidOperation as error:
        raise ValueError("Amount and rate must be valid decimals.") from error
    if not value.is_finite() or not exchange_rate.is_finite() or exchange_rate <= 0:
        raise ValueError("Amount and rate must be finite; rate must be positive.")
    return (value * exchange_rate).quantize(Decimal("0.01"))


def get_rates(base: str, cache_path: Path) -> dict[str, str]:
    """Fetch a rate table or use the most recently cached table offline."""
    base = base.upper()
    try:
        with urlopen(f"https://open.er-api.com/v6/latest/{base}", timeout=8) as response:
            data = json.loads(response.read().decode("utf-8"))
        if data.get("result") != "success" or not isinstance(data.get("rates"), dict):
            raise RateError(f"Rate service rejected base currency: {base}")
        rates = {code: str(value) for code, value in data["rates"].items()}
        cache_path.parent.mkdir(parents=True, exist_ok=True)
        cache_path.write_text(json.dumps({"base": base, "rates": rates}), encoding="utf-8")
        return rates
    except (URLError, TimeoutError, OSError, json.JSONDecodeError):
        try:
            cached = json.loads(cache_path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as error:
            raise RateError("Rate service is unavailable and no valid cache exists.") from error
        if cached.get("base") != base or not isinstance(cached.get("rates"), dict):
            raise RateError(f"No cached rates for {base}.") from None
        return cached["rates"]


def main() -> None:
    """Run the converter CLI."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("amount")
    parser.add_argument("base")
    parser.add_argument("target")
    parser.add_argument(
        "--cache",
        type=Path,
        default=Path.home() / ".currency-converter" / "rates.json",
    )
    args = parser.parse_args()
    try:
        rates = get_rates(args.base, args.cache)
        result = convert(args.amount, rates[args.target.upper()])
        print(f"{result} {args.target.upper()}")
    except (KeyError, RateError, ValueError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
