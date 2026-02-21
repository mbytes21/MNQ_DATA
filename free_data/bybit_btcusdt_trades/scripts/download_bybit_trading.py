#!/usr/bin/env python3
"""Download Bybit public trading archive files for a symbol/date range."""

from __future__ import annotations

import argparse
import datetime as dt
import time
import urllib.error
import urllib.request
from pathlib import Path


BASE_URL = "https://public.bybit.com/trading"


def parse_date(value: str) -> dt.date:
    return dt.datetime.strptime(value, "%Y-%m-%d").date()


def iter_dates(start: dt.date, end: dt.date):
    current = start
    step = dt.timedelta(days=1)
    while current <= end:
        yield current
        current += step


def build_url(symbol: str, day: dt.date) -> str:
    d = day.isoformat()
    return f"{BASE_URL}/{symbol}/{symbol}{d}.csv.gz"


def build_out_path(outdir: Path, symbol: str, day: dt.date) -> Path:
    d = day.isoformat()
    return outdir / f"{symbol}{d}.csv.gz"


def download(url: str, out_path: Path, timeout: int, retries: int) -> bool:
    tmp_path = out_path.with_suffix(out_path.suffix + ".part")
    last_error: Exception | None = None
    for attempt in range(1, retries + 1):
        try:
            with urllib.request.urlopen(url, timeout=timeout) as resp:
                if resp.status != 200:
                    raise RuntimeError(f"HTTP {resp.status}")
                with tmp_path.open("wb") as f:
                    while True:
                        chunk = resp.read(1024 * 1024)
                        if not chunk:
                            break
                        f.write(chunk)
            tmp_path.replace(out_path)
            return True
        except (urllib.error.URLError, TimeoutError, RuntimeError) as exc:
            last_error = exc
            if tmp_path.exists():
                tmp_path.unlink(missing_ok=True)
            if attempt < retries:
                time.sleep(min(3 * attempt, 10))
    if last_error is not None:
        print(f"FAILED {url} -> {last_error}")
    return False


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Download Bybit public trading files for a symbol/date range."
    )
    parser.add_argument("--symbol", default="BTCUSDT", help="Symbol, e.g. BTCUSDT")
    parser.add_argument("--start", required=True, type=parse_date, help="YYYY-MM-DD")
    parser.add_argument("--end", required=True, type=parse_date, help="YYYY-MM-DD")
    parser.add_argument(
        "--outdir",
        default="free_data/bybit_btcusdt_trades/raw",
        help="Output directory",
    )
    parser.add_argument(
        "--timeout",
        type=int,
        default=120,
        help="Per-request timeout in seconds (default: 120)",
    )
    parser.add_argument(
        "--retries",
        type=int,
        default=3,
        help="Retry attempts per file (default: 3)",
    )
    parser.add_argument(
        "--overwrite",
        action="store_true",
        help="Overwrite existing files",
    )
    args = parser.parse_args()

    if args.end < args.start:
        raise SystemExit("--end must be >= --start")

    outdir = Path(args.outdir)
    outdir.mkdir(parents=True, exist_ok=True)

    total = 0
    ok = 0
    for day in iter_dates(args.start, args.end):
        total += 1
        url = build_url(args.symbol, day)
        out_path = build_out_path(outdir, args.symbol, day)
        if out_path.exists() and not args.overwrite:
            print(f"SKIP {out_path.name}")
            ok += 1
            continue
        print(f"GET  {out_path.name}")
        if download(url, out_path, timeout=args.timeout, retries=args.retries):
            ok += 1

    print(f"Done: {ok}/{total} files ready in {outdir}")
    return 0 if ok == total else 1


if __name__ == "__main__":
    raise SystemExit(main())
