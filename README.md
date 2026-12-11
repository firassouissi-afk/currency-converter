# Currency Converter

Convert currency amounts using a free exchange-rate endpoint, with a local rate cache for offline fallback.

## Features

- No API key required
- Cached rate tables
- Clear offline and invalid-currency errors

## Tech stack

Python 3.10+ standard library (`urllib`, `json`, `decimal`).

## Installation

```console
python -m pip install -r requirements.txt
```

## Usage

```console
python main.py 25 USD EUR
python main.py 25 USD EUR --cache ./rates.json
```

The first request fetches current rates; a successful response is cached in the user's home directory.

## How it works

The converter requests a base-currency rate table from open.er-api.com. If the request fails, a previously cached table is used. Calculations use `Decimal` for predictable rounding.

## Project structure

```text
05-currency-converter/
├── main.py
└── tests/
    └── test_converter.py
```

## Running the tests

```console
python -m pytest
```

## Possible improvements

- Add cache expiration and a command to refresh rates
- Support historical rate queries

## License (MIT)

See [LICENSE](LICENSE).
