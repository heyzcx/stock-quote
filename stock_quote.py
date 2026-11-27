#!/usr/bin/env python3
"""stock-quote: fetch the latest quote for one or more stock symbols.

Uses Stooq's free CSV endpoint (no API key required) and the standard
library only.

Usage:
    python3 stock_quote.py AAPL MSFT 0700.HK
    python3 stock_quote.py --csv quotes.csv AAPL
    python3 stock_quote.py --json AAPL MSFT

Symbol format: US tickers as-is (AAPL), other markets with a Stooq
suffix, e.g. 0700.HK (Hong Kong), 7203.JP (Tokyo), BMW.DE (Xetra).
"""

import argparse
import csv
import io
import json
import sys
import urllib.error
import urllib.request

STOOQ_URL = "https://stooq.com/q/l/?s={symbols}&f=sd2t2ohlcv&h&e=csv"
HEADERS = {"User-Agent": "stock-quote/1.0 (+https://github.com/heyzcx/stock-quote)"}


def parse_csv(text):
    """Parse a Stooq CSV response into a list of quote dicts.

    Rows with 'N/D' values (unknown symbol) are returned with
    ``price`` set to None so the caller can report them.
    """
    quotes = []
    reader = csv.DictReader(io.StringIO(text))
    for row in reader:
        symbol = (row.get("Symbol") or "").strip()
        if not symbol:
            continue
        close = (row.get("Close") or "").strip()
        try:
            price = float(close) if close and close != "N/D" else None
        except ValueError:
            price = None
        try:
            volume = int(row.get("Volume") or 0)
        except ValueError:
            volume = None
        quote = {
            "symbol": symbol,
            "date": (row.get("Date") or "").strip(),
            "time": (row.get("Time") or "").strip(),
            "open": _num(row.get("Open")),
            "high": _num(row.get("High")),
            "low": _num(row.get("Low")),
            "close": price,
            "volume": volume,
        }
        quote["change_pct"] = _change_pct(quote["open"], price)
        quotes.append(quote)
    return quotes


def _num(value):
    try:
        return float(value) if value and value != "N/D" else None
    except (TypeError, ValueError):
        return None


def _change_pct(open_price, close_price):
    if open_price is None or close_price is None or open_price == 0:
        return None
    return round((close_price - open_price) / open_price * 100, 2)


def fetch_quotes(symbols):
    """Download quotes for *symbols* from Stooq, return parsed rows."""
    url = STOOQ_URL.format(symbols=",".join(symbols))
    req = urllib.request.Request(url, headers=HEADERS)
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            text = resp.read().decode("utf-8", "replace")
    except urllib.error.URLError as exc:
        raise RuntimeError(f"could not reach Stooq: {exc}") from exc
    return parse_csv(text)


def format_text(quote):
    """One human-readable line per quote."""
    if quote["close"] is None:
        return f'{quote["symbol"]}: no data (unknown symbol?)'
    parts = [f'{quote["symbol"]}: {quote["close"]}']
    if quote["change_pct"] is not None:
        sign = "+" if quote["change_pct"] >= 0 else ""
        parts.append(f"({sign}{quote['change_pct']}% vs open)")
    if quote["date"]:
        parts.append(f'as of {quote["date"]} {quote["time"]}'.rstrip())
    if quote["volume"]:
        parts.append(f'vol {quote["volume"]:,}')
    return " ".join(parts)


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Show the latest quote for stock symbols (Stooq, no API key)."
    )
    parser.add_argument("symbols", nargs="+", help="ticker symbols, e.g. AAPL 0700.HK")
    parser.add_argument("--csv", metavar="FILE",
                        help="read a Stooq-format CSV file instead of the network")
    parser.add_argument("--json", action="store_true",
                        help="print quotes as JSON instead of text")
    args = parser.parse_args(argv)

    symbols = [s.upper() for s in args.symbols]
    if args.csv:
        try:
            with open(args.csv, encoding="utf-8") as fh:
                quotes = parse_csv(fh.read())
        except OSError as exc:
            print(f"error: cannot read {args.csv}: {exc}", file=sys.stderr)
            return 1
    else:
        try:
            quotes = fetch_quotes(symbols)
        except RuntimeError as exc:
            print(f"error: {exc}", file=sys.stderr)
            return 1

    if args.json:
        print(json.dumps(quotes, indent=2))
    else:
        for quote in quotes:
            print(format_text(quote))
    return 0


if __name__ == "__main__":
    sys.exit(main())
