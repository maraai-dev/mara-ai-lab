"""Public data sources, cached on disk. No API keys."""
from __future__ import annotations

import json
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import requests

CACHE = Path(__file__).resolve().parent.parent / "cache"
BINANCE = "https://data-api.binance.vision/api/v3/klines"   # public mirror, works from CI too
FNG = "https://api.alternative.me/fng/"


def _get(url, params):
    for attempt in range(5):
        try:
            r = requests.get(url, params=params, timeout=30)
            r.raise_for_status()
            return r.json()
        except (requests.RequestException, ValueError):
            if attempt == 4:
                raise
            time.sleep(2 ** attempt)


def _cached(name: str, fetch, max_age_h: float = 12):
    CACHE.mkdir(exist_ok=True)
    path = CACHE / name
    if path.exists() and time.time() - path.stat().st_mtime < max_age_h * 3600:
        return json.loads(path.read_text())
    data = fetch()
    path.write_text(json.dumps(data))
    return data


def daily(symbol: str = "BTCUSDT") -> dict[str, np.ndarray]:
    """All closed daily candles of a Binance spot pair: day (datetime64[D]) and close."""
    def fetch():
        rows, start = [], 0
        now = int(time.time() * 1000)
        while True:
            batch = _get(BINANCE, {"symbol": symbol, "interval": "1d", "startTime": start, "limit": 1000})
            if not batch:
                break
            rows += [[k[0], float(k[4])] for k in batch if k[6] < now]
            start = batch[-1][0] + 86_400_000
            if len(batch) < 1000:
                break
            time.sleep(0.1)
        return rows
    rows = _cached(f"{symbol}_1d.json", fetch)
    a = np.array(rows, dtype=float)
    return {"day": (a[:, 0] // 86_400_000).astype("int64").astype("datetime64[D]"), "close": a[:, 1]}


def hourly(symbol: str = "BTCUSDT") -> dict[str, np.ndarray]:
    """All closed hourly candles of a Binance spot pair: hour (hours since epoch, UTC), open, high, low, close."""
    def fetch():
        now, step = int(time.time() * 1000), 1000 * 3_600_000
        first = _get(BINANCE, {"symbol": symbol, "interval": "1h", "startTime": 0, "limit": 1})[0][0]

        def page(start):
            return _get(BINANCE, {"symbol": symbol, "interval": "1h", "startTime": start,
                                  "endTime": start + step - 1, "limit": 1000})
        with ThreadPoolExecutor(6) as pool:
            pages = pool.map(page, range(first, now, step))
            return [[k[0] // 3_600_000] + [float(v) for v in k[1:5]] for p in pages for k in p if k[6] < now]
    a = np.array(_cached(f"{symbol}_1h.json", fetch), dtype=float)
    return {"hour": a[:, 0].astype("int64"), "open": a[:, 1], "high": a[:, 2], "low": a[:, 3], "close": a[:, 4]}


def fear_greed() -> dict[str, np.ndarray]:
    """Crypto Fear & Greed Index (alternative.me), daily since Feb 2018: day and value 0..100."""
    raw = _cached("fng.json", lambda: _get(FNG, {"limit": 0, "format": "json"})["data"])
    rows = sorted((int(x["timestamp"]) // 86400, int(x["value"])) for x in raw)
    a = np.array(rows, dtype="int64")
    return {"day": a[:, 0].astype("datetime64[D]"), "value": a[:, 1].astype(float)}


def align(a_day, b_day):
    """Indices into a and b for the days both have."""
    common, ia, ib = np.intersect1d(a_day, b_day, return_indices=True)
    return common, ia, ib


def stamp() -> str:
    return f"{datetime.now(timezone.utc):%Y-%m-%d %H:%M} UTC"
