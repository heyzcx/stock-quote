# stock-quote

Show the latest quote for one or more stock symbols from the terminal — zero-dependency Python CLI.

Quotes come from Stooq's free CSV endpoint, so no API key or account is needed. US tickers work as-is (`AAPL`); other markets use a Stooq suffix, e.g. `0700.HK` (Hong Kong), `7203.JP` (Tokyo), `BMW.DE` (Xetra).

## Requirements

- Python 3.8+
- Internet access (Stooq)

## Usage

```sh
python3 stock_quote.py AAPL MSFT 0700.HK
# AAPL.US: 271.2 (+1.01% vs open) as of 2026-11-26 22:00:00 vol 45,231,000
# MSFT.US: 512.4 (-0.32% vs open) as of 2026-11-26 22:00:00 vol 18,204,000
# 0700.HK: 612.0 (+0.66% vs open) as of 2026-11-27 16:08:00 vol 21,930,000
```

JSON output for scripts:

```sh
python3 stock_quote.py --json AAPL MSFT
```

Read a saved Stooq-format CSV instead of the network (useful offline or for testing):

```sh
python3 stock_quote.py --csv quotes.csv AAPL
```

Unknown symbols print `no data` instead of crashing, and a failed download exits with a clear error message.

## Example

```sh
$ python3 stock_quote.py --csv sample.csv AAPL.US
AAPL.US: 271.2 (+1.01% vs open) as of 2026-11-26 22:00:00 vol 45,231,000
```

## Notes

- Prices are delayed quotes from Stooq, not real-time data.
- Change % is measured against the day's open, since Stooq's free feed has no previous close.
