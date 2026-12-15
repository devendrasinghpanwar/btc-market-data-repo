# BTC Market Data & Indicator Report

A Python script that pulls Bitcoin (BTC/USDT) market data from the Binance public API, cleans it into a structured dataset, calculates common technical indicators, and prints a readable trend/volatility report.

## Overview
This project was built as a personal data-analysis exercise to practice an end-to-end workflow:
- **Extract** time-series candlestick (OHLCV) data from a public REST API
- **Transform** raw JSON into a clean pandas DataFrame (types, timestamps, selected fields)
- **Analyze** price data using technical indicators
- **Report** a consistent, repeatable summary for multiple timeframes

> Note: This is for learning/data analysis only. It is not financial advice and does not predict prices.

## Features (`btc_ta.py`)
- Fetches BTC/USDT klines for multiple intervals: **1W, 1D, 4H, 1H**
- Cleans and structures data (numeric OHLCV fields, datetime conversion)
- Calculates:
  - **EMA** (20, 50, 100, 200)
  - **RSI** (14)
  - **ATR** (14), including ATR as % of price
- Reports for each timeframe:
  - Latest open/high/low/close
  - EMA values and whether price is above/below each EMA (+ % distance)
  - RSI and ATR
  - Recent swing high/low pivots
  - 20-period and 52-period high/low range

## Additional Script (`btc_ta2.py`)
A smaller follow-up analysis script that:
- Calculates daily/weekly RSI
- Checks RSI at selected swing-low dates (divergence check)
- Prints Fibonacci retracement levels for selected price swings

## Tech Stack
- **Python**
- **pandas**, **NumPy**
- **Binance public REST API** (no API key required)
- Standard library: `json`, `urllib.request`, `datetime`

## Project Structure
```text
.
├── btc_ta.py          # Main indicator report (EMA/RSI/ATR, multi-timeframe)
├── btc_ta2.py         # RSI divergence + Fibonacci retracement check
├── requirements.txt   # Python dependencies
└── README.md
