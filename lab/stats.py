"""Small, dependency-free statistics used across experiments."""
from __future__ import annotations

import numpy as np


def equity_from_positions(pos: np.ndarray, close: np.ndarray, fee: float = 0.001) -> np.ndarray:
    """pos[i] is decided at the close of day i and earns day i -> i+1. Returns daily strategy returns."""
    rets = np.diff(close) / close[:-1]
    p = pos[:-1]
    ch = np.abs(np.diff(p, prepend=0.0))
    return p * rets - ch * fee


def summary(r: np.ndarray, per_year: int = 365) -> dict:
    eq = np.cumprod(1 + r)
    peak = np.maximum.accumulate(eq)
    sd = r.std()
    years = len(r) / per_year
    return {
        "return": float(eq[-1] - 1),
        "cagr": float(eq[-1] ** (1 / years) - 1) if eq[-1] > 0 and years > 0 else -1.0,
        "max_dd": float(((eq - peak) / peak).min()),
        "sharpe": float(r.mean() / sd * np.sqrt(per_year)) if sd > 0 else 0.0,
    }


def random_entry_pvalue(event_values: np.ndarray, all_values: np.ndarray, n: int = 5000, seed: int = 0) -> float:
    """Share of random same-size samples (from all days) whose mean is >= the events' mean.
    Small = the events really were better than picking random days."""
    rng = np.random.default_rng(seed)
    k = len(event_values)
    if k == 0:
        return float("nan")
    target = event_values.mean()
    sims = rng.choice(all_values, size=(n, k), replace=True).mean(axis=1)
    return float((sims >= target).mean())
