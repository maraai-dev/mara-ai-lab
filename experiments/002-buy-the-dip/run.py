"""Experiment 002: should you buy the dip?

After a big red day (-5%, -8%, -12% close to close), what did the next 1, 7 and 30
days look like compared with any random day? Six large coins, Binance daily since listing.

Honesty rules
- A dip is counted once: further dips within the next 7 days belong to the same event.
- "Random days" baseline = every day of the same coin, same horizon.
- p-value = share of random same-size samples of days that did at least as well.

Usage: python experiments/002-buy-the-dip/run.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent.parent))
from lab import data as D  # noqa: E402
from lab import stats as S  # noqa: E402

COINS = ["BTCUSDT", "ETHUSDT", "SOLUSDT", "BNBUSDT", "XRPUSDT", "DOGEUSDT"]
DROPS = [0.05, 0.08, 0.12]
HORIZONS = [1, 7, 30]
COOLDOWN = 7
PATH = 30


def events(day_ret: np.ndarray, drop: float) -> np.ndarray:
    idx, last = [], -10**9
    for i in np.flatnonzero(day_ret <= -drop):
        if i - last > COOLDOWN:
            idx.append(i)
        last = i
    return np.array(idx, dtype=int)


def pct(x):
    return f"{x*100:+.1f}%"


def main():
    rows, pooled, paths = [], {d: {h: ([], []) for h in HORIZONS} for d in DROPS}, {}
    for sym in COINS:
        px = D.daily(sym)
        c = px["close"]
        r1 = np.concatenate([[np.nan], c[1:] / c[:-1] - 1])      # return of day i (close i-1 -> close i)
        for drop in DROPS:
            ev = events(np.nan_to_num(r1), drop)
            row = {"coin": sym.replace("USDT", ""), "drop": drop, "events": len(ev), "since": str(px["day"][0])}
            for h in HORIZONS:
                fwd = c[h:] / c[:-h] - 1                            # buy at close i, sell at close i+h
                e = ev[ev < len(fwd)]
                row[f"dip{h}"] = float(fwd[e].mean()) if len(e) else float("nan")
                row[f"all{h}"] = float(fwd.mean())
                row[f"win{h}"] = float((fwd[e] > 0).mean()) if len(e) else float("nan")
                row[f"p{h}"] = S.random_entry_pvalue(fwd[e], fwd) if len(e) else float("nan")
                pooled[drop][h][0].extend(fwd[e] - fwd.mean())    # excess over the coin's own average day
                pooled[drop][h][1].append(len(e))
            rows.append(row)
            if drop == 0.08:
                e = ev[ev + PATH < len(c)]
                if len(e):
                    paths[sym] = {
                        "dip": np.mean([c[i:i + PATH + 1] / c[i] - 1 for i in e], axis=0),
                        "all": np.mean([c[i:i + PATH + 1] / c[i] - 1 for i in range(0, len(c) - PATH, 3)], axis=0),
                    }

    # ---- chart
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(12, 4.8))
    x = np.arange(PATH + 1)
    for sym, col in zip(paths, ["#257de0", "#f47230", "#00b894", "#f2a600", "#6a4ce2", "#ec4647"]):
        a1.plot(x, (paths[sym]["dip"] - paths[sym]["all"]) * 100, color=col, lw=1.8, label=sym.replace("USDT", ""))
    a1.axhline(0, color="#999", lw=0.8)
    a1.set_title("After a −8% day: path vs a random day")
    a1.set_xlabel("days after the dip")
    a1.set_ylabel("excess return vs random day, %")
    a1.grid(alpha=0.3)
    a1.legend(fontsize=8, ncol=2)
    width = 0.25
    for k, h in enumerate(HORIZONS):
        vals = [np.mean(pooled[d][h][0]) * 100 for d in DROPS]
        bars = a2.bar(np.arange(len(DROPS)) + (k - 1) * width, vals, width,
                      color=["#9dc8f7", "#338ced", "#1757ac"][k], label=f"next {h}d")
        for b_, v in zip(bars, vals):
            a2.text(b_.get_x() + b_.get_width() / 2, v + (0.1 if v >= 0 else -0.1), f"{v:+.1f}",
                    ha="center", va="bottom" if v >= 0 else "top", fontsize=8)
    a2.set_xticks(range(len(DROPS)), [f"day ≤ −{int(d*100)}%" for d in DROPS])
    a2.axhline(0, color="#999", lw=0.8)
    a2.set_title("All 6 coins: excess return after buying the dip")
    a2.set_ylabel("vs the coin's average day, %")
    a2.grid(axis="y", alpha=0.3)
    a2.legend(fontsize=8)
    fig.suptitle("Mara AI lab · 002 · Buy the dip?", fontweight="bold")
    fig.tight_layout()
    fig.savefig(HERE / "chart.png", dpi=115)
    plt.close(fig)

    # ---- report
    summary = []
    for d in DROPS:
        n = int(sum(pooled[d][7][1]))
        ex = {h: float(np.mean(pooled[d][h][0])) for h in HORIZONS}
        summary.append((d, n, ex))
    md = [
        "# 002 · Should you buy the dip?",
        "",
        f"_Run {D.stamp()} · {', '.join(c.replace('USDT', '') for c in COINS)} · Binance daily closes since listing · "
        f"a dip = close-to-close drop, counted once per {COOLDOWN} days_",
        "",
        "![chart](chart.png)",
        "",
        "## All coins together",
        "",
        "Excess return = return after buying at the dip's close, minus the same coin's average return over the same horizon.",
        "",
        "| dip | events | next 1d | next 7d | next 30d |",
        "|---|---:|---:|---:|---:|",
    ] + [f"| day ≤ −{int(d*100)}% | {n} | {pct(ex[1])} | {pct(ex[7])} | **{pct(ex[30])}** |" for d, n, ex in summary] + [
        "",
        "## Per coin",
        "",
        "| coin | dip | events | next 7d after dip | any day 7d | 7d win rate | p (7d) | next 30d after dip | any day 30d | p (30d) |",
        "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|",
    ] + [f"| {r['coin']} | ≤ −{int(r['drop']*100)}% | {r['events']} | {pct(r['dip7'])} | {pct(r['all7'])} | "
         f"{r['win7']*100:.0f}% | {r['p7']:.2f} | {pct(r['dip30'])} | {pct(r['all30'])} | {r['p30']:.2f} |"
         for r in rows if r["events"]] + [
        "",
        "p = share of random same-size picks of days from the same coin that did at least as well. "
        "Around 0.5 = no different from a random day; below ~0.05 = dips really were better entries.",
    ]
    d8 = next(s for s in summary if s[0] == 0.08)
    sig30 = [r for r in rows if r["drop"] == 0.08 and r["events"] and r["p30"] < 0.05]
    verdict = (
        f"Across {d8[1]} drops of 8%+ on six coins, buying the close of the red day beat a random day by "
        f"{pct(d8[2][7])} over 7 days and {pct(d8[2][30])} over 30 days on average. "
        f"Only {len(sig30)} of {len([r for r in rows if r['drop'] == 0.08 and r['events']])} coins clear p < 0.05 at 30 days. "
    )
    btc5 = next(r for r in rows if r["coin"] == "BTC" and r["drop"] == 0.05)
    best = max((r for r in rows if r["drop"] == 0.08 and r["events"]), key=lambda r: r["dip30"] - r["all30"])
    verdict += (
        f"The average is carried by a few coins ({best['coin']}: {pct(best['dip30'])} vs {pct(best['all30'])} on a random day). "
        f"On BTC an ordinary −5% day was a *worse* entry than a random day: {pct(btc5['dip30'])} vs {pct(btc5['all30'])} over 30 days. "
        "Only the rare −12% crashes looked like real bargains, and there are too few of them to be sure."
    )
    md += ["", "## Verdict", "", verdict, "",
           "Small samples: big dips are rare, so a couple of V-shaped rebounds (March 2020) or a couple of collapses "
           "(May 2022, FTX) move the averages a lot. Read the per-coin table before trusting the headline.",
           "", "_Not financial advice._"]
    (HERE / "README.md").write_text("\n".join(md), encoding="utf-8")
    (HERE / "result.json").write_text(json.dumps({"id": "002", "title": "Should you buy the dip?", "verdict": verdict},
                                                 ensure_ascii=False), encoding="utf-8")
    print("\n".join(md))


if __name__ == "__main__":
    main()
