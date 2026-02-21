# Bybit BTCUSDT Tick Data (Free, Exchange-Native)

This folder contains free historical tick trade data downloaded from:

- `https://public.bybit.com/trading/BTCUSDT/`

These files are raw compressed CSVs published by Bybit and are useful for:

- high-frequency trade replay
- order-flow analytics (aggressor side, microstructure)
- generating bar data for backtests

## Included in this commit

- `raw/BTCUSDT2026-02-13.csv.gz`
- `raw/BTCUSDT2026-02-14.csv.gz`
- `raw/BTCUSDT2026-02-15.csv.gz`
- `raw/BTCUSDT2026-02-16.csv.gz`
- `raw/BTCUSDT2026-02-17.csv.gz`
- `raw/BTCUSDT2026-02-18.csv.gz`
- `raw/BTCUSDT2026-02-19.csv.gz`
- `manifest_2026-02-13_to_2026-02-19.csv`
- `derived/BTCUSDT_last_1m.csv`
- `derived/BTCUSDT_buy_taker_1m.csv`
- `derived/BTCUSDT_sell_taker_1m.csv`

Coverage in this commit:

- UTC dates: `2026-02-13` through `2026-02-19`
- compressed bytes: `552,302,669` (~526.7 MiB)
- raw trade rows: `15,691,128`

## Schema (raw files)

Header observed:

`timestamp,symbol,side,size,price,tickDirection,trdMatchID,grossValue,homeNotional,foreignNotional,RPI`

Notes:

- `timestamp` is epoch seconds with fractional milliseconds.
- `side` is the aggressor side (`Buy`/`Sell`).
- This dataset is trade tape, not full L2 orderbook snapshots.

## Automation scripts

- `scripts/download_bybit_trading.py`
  - Download any symbol/date range from Bybit trading archive.
- `scripts/trades_to_1m.py`
  - Convert raw tick trades to 1-minute OHLCV CSVs.

Example:

```powershell
python free_data/bybit_btcusdt_trades/scripts/download_bybit_trading.py `
  --symbol BTCUSDT `
  --start 2025-01-01 `
  --end 2025-12-31 `
  --outdir free_data/bybit_btcusdt_trades/raw

python free_data/bybit_btcusdt_trades/scripts/trades_to_1m.py `
  --input-glob "free_data/bybit_btcusdt_trades/raw/BTCUSDT*.csv.gz" `
  --outdir free_data/bybit_btcusdt_trades/derived
```
