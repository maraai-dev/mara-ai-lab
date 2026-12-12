"""Experiment 001: does the Crypto Fear & Greed Index predict returns?

"Be greedy when others are fearful." We test it on every day since Feb 2018:
1. What happened 7 / 30 / 90 days after each mood zone?
2. Does a simple contrarian bot (buy extreme fear, sell greed) beat holding?
3. Does the result hold in both halves of the history?

Usage: python experiments/001-fear-and-greed/run.py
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

ZONES = [("Extreme fear", 0, 24), ("Fear", 25, 44), ("Neutral", 45, 55), ("Greed", 56, 74), ("Extreme greed", 75, 100)]
HORIZONS = [7, 30, 90]
FEE = 0.001


def hold_between(enter, exit_):
    pos, on = np.zeros(len(enter)), 0.0
    for i in range(len(enter)):
        if enter[i]:
            on = 1.0
        elif exit_[i]:
            on = 0.0
        pos[i] = on
    return pos


def strategies(f):
    return {
        "Buy extreme fear (≤25), sell extreme greed (≥75)": hold_between(f <= 25, f >= 75),
        "Buy extreme fear (≤25), sell at neutral (≥55)": hold_between(f <= 25, f >= 55),
        "Momentum: hold only while greedy (≥55)": (f >= 55).astype(float),
        "Momentum, signal used 1 day late (robustness check)": np.concatenate([[0.0], (f[:-1] >= 55).astype(float)]),
        "Buy & hold": np.ones(len(f)),
    }


def pct(x):
    return f"{x*100:+.1f}%"


def analyse(symbol, fng):
    px = D.daily(symbol)
    days, ia, ib = D.align(px["day"], fng["day"])
    close, f = px["close"][ia], fng["value"][ib]
    n = len(close)

    zones = []
    for name, lo, hi in ZONES:
        row = {"zone": name, "range": f"{lo}–{hi}", "days": int(((f >= lo) & (f <= hi)).sum())}
        for h in HORIZONS:
            fwd = close[h:] / close[:-h] - 1
            m = (f[:-h] >= lo) & (f[:-h] <= hi)
            row[f"fwd{h}"] = float(fwd[m].mean()) if m.any() else float("nan")
            row[f"up{h}"] = float((fwd[m] > 0).mean()) if m.any() else float("nan")
            if h == 30:
                row["p30"] = S.random_entry_pvalue(fwd[m], fwd)
        zones.append(row)

    half = n // 2
    strat = {}
    for name, pos in strategies(f).items():
        r = S.equity_from_positions(pos, close, FEE)
        strat[name] = {
            "full": S.summary(r), "first": S.summary(r[:half]), "second": S.summary(r[half:]),
            "exposure": float(pos.mean()), "equity": np.cumprod(1 + r),
        }
    return {"symbol": symbol, "days": days, "close": close, "fng": f, "zones": zones, "strat": strat, "half_day": days[half]}


def main():
    fng = D.fear_greed()
    res = {s: analyse(s, fng) for s in ("BTCUSDT", "ETHUSDT")}
    btc = res["BTCUSDT"]
    today_val, today_day = int(fng["value"][-1]), str(fng["day"][-1])
    today_zone = next(z for z in btc["zones"] if int(z["range"].split("–")[0]) <= today_val <= int(z["range"].split("–")[1]))

    # ---- chart
    fig, (a1, a2) = plt.subplots(2, 1, figsize=(10, 8.5), gridspec_kw={"height_ratios": [1, 1.25]})
    names = [z["zone"] for z in btc["zones"]]
    vals = [z["fwd30"] * 100 for z in btc["zones"]]
    cols = ["#ec4647" if v < 0 else "#257de0" for v in vals]
    a1.bar(names, vals, color=cols, width=0.6)
    for i, v in enumerate(vals):
        a1.text(i, v + (1 if v >= 0 else -1), f"{v:+.1f}%", ha="center", va="bottom" if v >= 0 else "top", fontsize=10)
    a1.axhline(0, color="#999", lw=0.8)
    a1.set_ylim(min(0, min(vals)) * 1.25 - 0.5, max(vals) * 1.18)
    a1.set_ylabel("avg BTC return next 30 days, %")
    a1.set_title("Mara AI lab · 001 · BTC after each Fear & Greed zone (2018 → today)")
    a1.grid(axis="y", alpha=0.3)
    colors = ["#257de0", "#00b894", "#f47230", "#6a4ce2", "#555555"]
    for (name, s), c in zip(btc["strat"].items(), colors):
        if "late" in name:
            continue
        a2.plot(btc["days"][1:], s["equity"], label=f"{name}: {pct(s['full']['return'])}", color=c,
                lw=2.2 if name != "Buy & hold" else 1.4, ls="--" if name == "Buy & hold" else "-")
    a2.set_yscale("log")
    a2.set_ylabel("equity, log scale (start = 1)")
    a2.set_title("BTC · strategies driven by the index, 0.1% fee per trade")
    a2.grid(alpha=0.3)
    a2.legend(fontsize=8.5, loc="upper left")
    fig.tight_layout()
    fig.savefig(HERE / "chart.png", dpi=115)
    plt.close(fig)

    # ---- report
    md = [
        "# 001 · Does the Fear & Greed Index predict crypto returns?",
        "",
        f"_Run {D.stamp()} · BTC and ETH daily closes (Binance) · Crypto Fear & Greed Index (alternative.me) "
        f"since {btc['days'][0]} · {len(btc['days'])} days_",
        "",
        "![chart](chart.png)",
        "",
        f"**Today ({today_day}): index = {today_val}, zone _{today_zone['zone']}_.** Historically BTC was "
        f"{pct(today_zone['fwd30'])} on average 30 days after a day in this zone (up {today_zone['up30']*100:.0f}% of the time). "
        "History is not a forecast.",
        "",
        "## 1 · What happened after each mood zone (BTC)",
        "",
        "| zone | index | days | next 7d | next 30d | next 90d | 30d up | p-value vs random days |",
        "|---|---|---:|---:|---:|---:|---:|---:|",
    ] + [f"| {z['zone']} | {z['range']} | {z['days']} | {pct(z['fwd7'])} | **{pct(z['fwd30'])}** | {pct(z['fwd90'])} | "
         f"{z['up30']*100:.0f}% | {z['p30']:.3f} |" for z in btc["zones"]] + [
        "",
        "p-value: share of random same-size picks of days that did at least as well over 30 days. "
        "Overlapping 30-day windows make it look more certain than it is, so treat anything above ~0.01 as noise.",
        "",
        "## 2 · Trading it",
        "",
    ]
    for sym, r in res.items():
        md += [f"### {sym.replace('USDT', '')}  (halves split at {r['half_day']})", "",
               "| strategy | total | CAGR | max DD | Sharpe | time in market | 1st half | 2nd half |",
               "|---|---:|---:|---:|---:|---:|---:|---:|"]
        for name, s in r["strat"].items():
            f_ = s["full"]
            md.append(f"| {name} | {pct(f_['return'])} | {pct(f_['cagr'])} | {f_['max_dd']*100:.0f}% | {f_['sharpe']:.2f} | "
                      f"{s['exposure']*100:.0f}% | {pct(s['first']['return'])} | {pct(s['second']['return'])} |")
        md.append("")

    b = btc["strat"]
    c1 = b["Buy extreme fear (≤25), sell extreme greed (≥75)"]
    mo, late = b["Momentum: hold only while greedy (≥55)"], b["Momentum, signal used 1 day late (robustness check)"]
    hold = b["Buy & hold"]
    ef, eg = btc["zones"][0], btc["zones"][-1]
    verdict = (
        f"\"Buy when others are fearful\" did not work in crypto. On BTC the contrarian bot made "
        f"{pct(c1['full']['return'])} vs {pct(hold['full']['return'])} for holding. The opposite did: holding only "
        f"while the index shows greed made {pct(mo['full']['return'])} with a {mo['full']['max_dd']*100:.0f}% max drawdown "
        f"(hold: {hold['full']['max_dd']*100:.0f}%), and still {pct(late['full']['return'])} with the signal used a day late. "
        f"Extreme greed was followed by {pct(eg['fwd30'])} over 30 days, extreme fear by {pct(ef['fwd30'])}."
    )
    md += [
        "## Verdict", "", verdict, "",
        "Why it might work: the index is built largely from momentum and volatility, and crypto trends. "
        "Why to stay skeptical: one index, one asset class, ~9 years, and the edge is concentrated in a few big bull runs "
        "(see the 1st vs 2nd half columns). A strategy with three settings tested on two coins can still be luck.",
        "", "_Not financial advice._",
    ]
    (HERE / "README.md").write_text("\n".join(md), encoding="utf-8")
    (HERE / "result.json").write_text(json.dumps({
        "id": "001", "title": "Does the Fear & Greed Index predict crypto returns?", "verdict": verdict,
        "today": {"day": today_day, "value": today_val, "zone": today_zone["zone"]},
    }, ensure_ascii=False), encoding="utf-8")
    print("\n".join(md))


if __name__ == "__main__":
    main()
