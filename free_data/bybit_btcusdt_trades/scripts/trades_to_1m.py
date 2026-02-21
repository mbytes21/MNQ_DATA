#!/usr/bin/env python3
"""Convert Bybit raw trade ticks (.csv.gz) to 1-minute OHLCV CSVs."""

from __future__ import annotations

import argparse
import csv
import gzip
from dataclasses import dataclass
from datetime import datetime, timezone
from glob import glob
from pathlib import Path


@dataclass
class Bar:
    open: float
    high: float
    low: float
    close: float
    volume: float
    count: int

    def update(self, price: float, size: float) -> None:
        if price > self.high:
            self.high = price
        if price < self.low:
            self.low = price
        self.close = price
        self.volume += size
        self.count += 1


def minute_key(epoch_seconds: float) -> int:
    return int(epoch_seconds // 60)


def key_to_dt_str(min_key: int) -> str:
    ts = min_key * 60
    return datetime.fromtimestamp(ts, tz=timezone.utc).strftime("%Y-%m-%d %H:%M:%S")


def update_dict(target: dict[int, Bar], k: int, price: float, size: float) -> None:
    bar = target.get(k)
    if bar is None:
        target[k] = Bar(price, price, price, price, size, 1)
    else:
        bar.update(price, size)


def write_bars(path: Path, bars: dict[int, Bar]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["datetime", "open", "high", "low", "close", "volume", "trade_count"])
        for k in sorted(bars):
            b = bars[k]
            writer.writerow(
                [
                    key_to_dt_str(k),
                    f"{b.open:.8f}",
                    f"{b.high:.8f}",
                    f"{b.low:.8f}",
                    f"{b.close:.8f}",
                    f"{b.volume:.8f}",
                    b.count,
                ]
            )


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Convert Bybit trade ticks to 1-minute OHLCV bars."
    )
    parser.add_argument(
        "--input-glob",
        required=True,
        help='Glob for input files, e.g. "free_data/.../raw/BTCUSDT*.csv.gz"',
    )
    parser.add_argument(
        "--outdir",
        default="free_data/bybit_btcusdt_trades/derived",
        help="Output directory",
    )
    args = parser.parse_args()

    files = sorted(glob(args.input_glob))
    if not files:
        raise SystemExit("No files matched --input-glob")

    all_bars: dict[int, Bar] = {}
    buy_bars: dict[int, Bar] = {}
    sell_bars: dict[int, Bar] = {}

    for path in files:
        print(f"Reading {path}")
        with gzip.open(path, "rt", encoding="utf-8", newline="") as f:
            reader = csv.DictReader(f)
            for row in reader:
                ts = float(row["timestamp"])
                price = float(row["price"])
                size = float(row["size"])
                side = row["side"].strip().lower()
                k = minute_key(ts)
                update_dict(all_bars, k, price, size)
                if side == "buy":
                    update_dict(buy_bars, k, price, size)
                elif side == "sell":
                    update_dict(sell_bars, k, price, size)

    outdir = Path(args.outdir)
    write_bars(outdir / "BTCUSDT_last_1m.csv", all_bars)
    write_bars(outdir / "BTCUSDT_buy_taker_1m.csv", buy_bars)
    write_bars(outdir / "BTCUSDT_sell_taker_1m.csv", sell_bars)
    print(f"Wrote 1m bars to {outdir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
