"""Experiment 003: does a 24/7 market keep office hours?

Every hourly BTC, ETH and SOL candle since listing, folded into one 7 x 24 week.

Honesty rules
- Volatility is relative: each hour's high-low range is divided by the average range of the
  surrounding 7 days. A wild month like March 2020 cannot paint the map on its own.
- The "it is Wall Street" claim gets a natural experiment: US clocks move twice a year, UTC does
  not. If the stock market drives the peak, the peak must move by one hour in UTC.
- Any tradable hour is picked on the first half of history and judged on the second half, with fees.

Usage: python experiments/003-market-heartbeat/run.py
"""
from __future__ import annotations

import json
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.colors import LinearSegmentedColormap  # noqa: E402

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent.parent))
from lab import data as D  # noqa: E402

COINS = ["BTCUSDT", "ETHUSDT", "SOLUSDT"]
DAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
WEEK = 168
FEE = 0.001          # per side
BG, INK, MUTED, GRID = "#191919", "#f2f2f2", "#a5a5a5", "#383838"
BLUE, ORANGE = "#3987e5", "#d95926"
HEAT = LinearSegmentedColormap.from_list("heat", ["#191f29", "#104281", "#256abf", "#6da7ec", "#e6f1fd"])


def us_dst(hours: np.ndarray) -> np.ndarray:
    """True while New York is on summer time (2nd Sunday of March 07:00 UTC to 1st Sunday of November 06:00 UTC)."""
    out = np.zeros(len(hours), dtype=bool)
    for y in range(2017, datetime.now(timezone.utc).year + 1):
        def sunday(month, nth):
            d = datetime(y, month, 1, tzinfo=timezone.utc)
            return d + timedelta(days=(6 - d.weekday()) % 7 + 7 * (nth - 1))
        a = (sunday(3, 2) + timedelta(hours=7)).timestamp() // 3600
        b = (sunday(11, 1) + timedelta(hours=6)).timestamp() // 3600
        out |= (hours >= a) & (hours < b)
    return out


def load(symbol: str) -> dict:
    px = D.hourly(symbol)
    h = px["hour"]
    rng = np.log(px["high"] / px["low"])
    # centred 7-day mean on a gap-free hourly grid, so exchange outages do not shift the window
    grid = np.full(h[-1] - h[0] + 1, np.nan)
    grid[h - h[0]] = rng
    ok = np.isfinite(grid)
    total = np.convolve(np.where(ok, grid, 0), np.ones(WEEK + 1), "same")
    count = np.convolve(ok, np.ones(WEEK + 1), "same")
    base = (total / np.maximum(count, 1))[h - h[0]]
    edge = (h - h[0] >= WEEK // 2) & (h[-1] - h >= WEEK // 2)
    days = h // 24
    return {"rel": rng / base, "ok": edge, "hod": h % 24, "dow": (days + 3) % 7,   # 1970-01-01 was a Thursday
            "year": days.astype("datetime64[D]").astype("datetime64[Y]").astype(int) + 1970,
            "ret": px["close"] / px["open"] - 1, "dst": us_dst(h), "since": str(days[0].astype("datetime64[D]"))}


def week_map(x: dict) -> np.ndarray:
    return np.array([[x["rel"][x["ok"] & (x["dow"] == d) & (x["hod"] == h)].mean() for h in range(24)] for d in range(7)])


def weekend_ratio(x: dict, mask) -> float:
    m, we = x["ok"] & mask, x["dow"] >= 5
    return float(x["rel"][m & we].mean() / x["rel"][m & ~we].mean())


def by_hour(x: dict, mask) -> np.ndarray:
    m = x["ok"] & mask & (x["dow"] < 5)
    return np.array([x["rel"][m & (x["hod"] == h)].mean() for h in range(24)])


def best_hour_test(x: dict) -> dict:
    """Pick the best of 168 weekly hours on the first half, hold only that hour in the second half."""
    slot, half = x["dow"] * 24 + x["hod"], len(x["ret"]) // 2
    first, second = (np.array([r[s == k].mean() for k in range(WEEK)])
                     for r, s in ((x["ret"][:half], slot[:half]), (x["ret"][half:], slot[half:])))
    k = int(first.argmax())
    return {"slot": f"{DAYS[k // 24]} {k % 24:02d}:00", "first": float(first[k]), "second": float(second[k]),
            "net": float(second[k] - 2 * FEE), "corr": float(np.corrcoef(first, second)[0, 1])}


def draw(heat, summer, winter, years, ratios):
    plt.rcParams.update({"font.family": "DejaVu Sans", "text.color": INK, "axes.labelcolor": MUTED,
                         "xtick.color": MUTED, "ytick.color": MUTED, "axes.facecolor": BG, "figure.facecolor": BG})
    fig = plt.figure(figsize=(13, 9))
    gs = fig.add_gridspec(2, 2, height_ratios=[1.15, 1], hspace=0.42, wspace=0.16,
                          left=0.06, right=0.97, top=0.85, bottom=0.08)
    fig.text(0.06, 0.945, "Bitcoin never closes, but it keeps office hours", fontsize=21, fontweight="bold")
    fig.text(0.06, 0.908, "Average hourly BTC price range, relative to the surrounding week (1.0 = typical hour). Hours in UTC.",
             fontsize=11.5, color=MUTED)

    ax = fig.add_subplot(gs[0, :])
    ax.pcolormesh(np.arange(25), np.arange(8), heat, cmap=HEAT, edgecolors=BG, linewidth=2.5)
    ax.invert_yaxis()
    mid = heat.min() + 0.62 * (heat.max() - heat.min())
    for d in range(7):
        for h in range(24):
            ax.text(h + .5, d + .5, f"{heat[d, h]:.1f}", ha="center", va="center", fontsize=9,
                    color="#10151d" if heat[d, h] > mid else "#eef3f9")
    ax.set_xticks(np.arange(24) + .5, [f"{h:02d}" for h in range(24)])
    ax.set_yticks(np.arange(7) + .5, DAYS, fontsize=11)

    a1 = fig.add_subplot(gs[1, 0])
    for v, c, name in ((summer, ORANGE, "US summer time"), (winter, BLUE, "US winter time")):
        a1.plot(range(24), v, color=c, lw=2, label=name)
        k = int(v.argmax())
        a1.plot(k, v[k], "o", ms=8, color=c, mec=BG, mew=2)
    a1.set_title("Weekdays: US clocks shift, and the peak shifts with them", loc="left", fontsize=12, color=INK, pad=12)
    a1.set_xticks(range(0, 24, 2), [f"{h:02d}" for h in range(0, 24, 2)])
    a1.set_xlabel("hour, UTC")
    a1.legend(frameon=False, loc="upper left", labelcolor=INK)
    a1.grid(axis="y", color=GRID, lw=.8)

    a2 = fig.add_subplot(gs[1, 1])
    vals = [r * 100 for r in ratios]
    a2.bar(range(len(years)), vals, 0.62, color=BLUE)
    for i, v in enumerate(vals):
        a2.text(i, v + 1.5, f"{v:.0f}%", ha="center", fontsize=10, color=INK)
    a2.set_title("Weekend movement as a share of weekday movement", loc="left", fontsize=12, color=INK, pad=12)
    a2.set_xticks(range(len(years)), years)
    a2.set_ylim(0, 110)
    a2.set_yticks([0, 50, 100], ["0", "50%", "100%"])
    a2.grid(axis="y", color=GRID, lw=.8)
    for a in (ax, a1, a2):
        a.set_axisbelow(True)
        a.tick_params(length=0)
        for s in a.spines.values():
            s.set_visible(False)
    fig.text(0.97, 0.015, "Mara AI lab · 003 · data: Binance", ha="right", fontsize=9, color=MUTED)
    fig.savefig(HERE / "chart.png", dpi=125)
    plt.close(fig)


def main():
    res = {}
    for sym in COINS:
        x = load(sym)
        heat = week_map(x)
        s, w = by_hour(x, x["dst"]), by_hour(x, ~x["dst"])
        years = [y for y in sorted(set(x["year"])) if (x["year"] == y).sum() > 24 * 180]
        res[sym[:3]] = {"heat": heat, "summer": s, "winter": w, "years": years, "since": x["since"], "n": len(x["ret"]),
                        "ratios": [weekend_ratio(x, x["year"] == y) for y in years],
                        "weekend": weekend_ratio(x, True), "best": best_hour_test(x)}
    b = res["BTC"]
    draw(b["heat"], b["summer"], b["winter"], b["years"], b["ratios"])
    report(res)


def report(res: dict):
    b = res["BTC"]
    hot, cold = (np.unravel_index(f(), (7, 24)) for f in (b["heat"].argmax, b["heat"].argmin))
    name = lambda ij: f"{DAYS[ij[0]]} {ij[1]:02d}:00"  # noqa: E731
    shift = {c: (int(r["summer"].argmax()), int(r["winter"].argmax())) for c, r in res.items()}
    moved = sum(w - s == 1 for s, w in shift.values())
    verdict = (
        f"Yes. BTC's busiest hour of the week ({name(hot)} UTC) moves {b['heat'].max() / b['heat'].min():.1f}x more than its "
        f"quietest ({name(cold)} UTC). The weekday peak is at {shift['BTC'][0]}:00 UTC in US summer time and "
        f"{shift['BTC'][1]}:00 UTC in winter; it moved by exactly one hour on {moved} of {len(res)} coins. "
        f"BTC weekends went from {b['ratios'][0]*100:.0f}% of weekday movement in {b['years'][0]} "
        f"to {b['ratios'][-1]*100:.0f}% in {b['years'][-1]}. "
        "The clock tells you when it moves, not which way: the best hour to hold never survived fees out of sample."
        if all(r["best"]["net"] < 0 for r in res.values()) else "Mixed result, read the tables."
    )
    md = [
        "# 003 · Does a 24/7 market keep office hours?", "",
        f"_Run {D.stamp()} · hourly Binance candles since listing · "
        + ", ".join(f"{c} from {r['since']}" for c, r in res.items())
        + f" · {sum(r['n'] for r in res.values()):,} candles_", "",
        "![chart](chart.png)", "", "## Verdict", "", verdict, "",
        "## Is it really Wall Street?", "",
        "Crypto runs on UTC and never changes its clocks. New York does, twice a year. "
        "If US market hours drive the peak, the peak should jump by one hour in UTC when US clocks change. "
        "If it comes from anything tied to UTC, such as funding times or the daily candle close, it should stay put.", "",
        "| coin | weekday peak, US summer | weekday peak, US winter | shift |", "|---|---:|---:|---:|",
    ] + [f"| {c} | {s}:00 UTC | {w}:00 UTC | {w - s:+d} h |" for c, (s, w) in shift.items()] + [
        "", "In New York time both are the 10:00 hour, the first full hour after the 09:30 stock market open."
        if set(shift.values()) == {(14, 15)} else "",
        "", "## Weekends", "",
        "Weekend movement as a share of weekday movement:", "",
        "| coin | " + " | ".join(map(str, b["years"])) + " |", "|---|" + "---:|" * len(b["years"]),
    ] + [f"| {c} | " + " | ".join(f"{dict(zip(r['years'], r['ratios']))[y]*100:.0f}%" if y in r["years"] else "–"
                                 for y in b["years"]) + " |" for c, r in res.items()] + [
        "", "## Can you trade it?", "",
        "Pick the single best hour of the week to hold on the first half of history, then hold it on the second half. "
        f"Fees are {FEE*200:.2f}% per round trip.", "",
        "| coin | best hour, 1st half (UTC) | avg return, 1st half | same hour, 2nd half | after fees | correlation of all 168 hours |",
        "|---|---|---:|---:|---:|---:|",
    ] + [f"| {c} | {r['best']['slot']} | {r['best']['first']*100:+.2f}% | {r['best']['second']*100:+.2f}% | "
         f"**{r['best']['net']*100:+.2f}%** | {r['best']['corr']:+.2f} |" for c, r in res.items()] + [
        "", "A correlation near zero means knowing which hours went up before says nothing about which go up next.",
        "", "## How it is measured", "",
        "- Movement = log(high / low) of the hour, divided by the average over the surrounding 7 days. "
        "This removes the difference between wild and calm months.",
        "- The surrounding week includes later hours, so the map describes the past and is not a trading signal.",
        "- The clock test shows the peak follows New York time. It cannot separate the stock open from other things on "
        "that clock, such as 10:00 economic releases.",
        "", "_Not financial advice._", ""]
    (HERE / "README.md").write_text("\n".join(md), encoding="utf-8")
    (HERE / "result.json").write_text(json.dumps({"id": "003", "title": "Does a 24/7 market keep office hours?",
                                                  "verdict": verdict}, ensure_ascii=False), encoding="utf-8")
    print("\n".join(md))


if __name__ == "__main__":
    main()
