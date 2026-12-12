# 001 · Does the Fear & Greed Index predict crypto returns?

_Run 2026-12-12 16:50 UTC · BTC and ETH daily closes (Binance) · Crypto Fear & Greed Index (alternative.me) since 2018-02-01 · 3232 days_

![chart](chart.png)

**Today (2026-12-12): index = 7, zone _Extreme fear_.** Historically BTC was +3.1% on average 30 days after a day in this zone (up 59% of the time). History is not a forecast.

## 1 · What happened after each mood zone (BTC)

| zone | index | days | next 7d | next 30d | next 90d | 30d up | p-value vs random days |
|---|---|---:|---:|---:|---:|---:|---:|
| Extreme fear | 0–24 | 708 | +0.6% | **+3.1%** | +2.6% | 59% | 0.728 |
| Fear | 25–44 | 928 | -0.2% | **+0.2%** | +9.5% | 48% | 1.000 |
| Neutral | 45–55 | 508 | +0.5% | **+3.5%** | +19.5% | 54% | 0.517 |
| Greed | 56–74 | 757 | +1.2% | **+4.8%** | +15.3% | 55% | 0.040 |
| Extreme greed | 75–100 | 331 | +3.3% | **+11.1%** | +35.6% | 56% | 0.000 |

p-value: share of random same-size picks of days that did at least as well over 30 days. Overlapping 30-day windows make it look more certain than it is, so treat anything above ~0.01 as noise.

## 2 · Trading it

### BTC  (halves split at 2022-07-09)

| strategy | total | CAGR | max DD | Sharpe | time in market | 1st half | 2nd half |
|---|---:|---:|---:|---:|---:|---:|---:|
| Buy extreme fear (≤25), sell extreme greed (≥75) | -44.2% | -6.4% | -78% | 0.15 | 70% | -60.7% | +42.2% |
| Buy extreme fear (≤25), sell at neutral (≥55) | -68.0% | -12.1% | -78% | -0.04 | 45% | -54.6% | -29.5% |
| Momentum: hold only while greedy (≥55) | +1494.7% | +36.7% | -38% | 1.04 | 35% | +845.8% | +68.6% |
| Momentum, signal used 1 day late (robustness check) | +1173.1% | +33.3% | -36% | 0.97 | 35% | +557.8% | +93.6% |
| Buy & hold | +408.6% | +20.2% | -77% | 0.61 | 100% | +133.8% | +117.5% |

### ETH  (halves split at 2022-07-09)

| strategy | total | CAGR | max DD | Sharpe | time in market | 1st half | 2nd half |
|---|---:|---:|---:|---:|---:|---:|---:|
| Buy extreme fear (≤25), sell extreme greed (≥75) | -93.8% | -27.0% | -95% | -0.09 | 70% | -91.0% | -31.1% |
| Buy extreme fear (≤25), sell at neutral (≥55) | -94.0% | -27.2% | -96% | -0.19 | 45% | -88.9% | -46.2% |
| Momentum: hold only while greedy (≥55) | +3442.7% | +49.6% | -45% | 1.10 | 35% | +1746.0% | +91.9% |
| Momentum, signal used 1 day late (robustness check) | +3325.3% | +49.1% | -46% | 1.09 | 35% | +1292.3% | +146.0% |
| Buy & hold | +39.0% | +3.8% | -91% | 0.47 | 100% | +16.7% | +19.1% |

## Verdict

"Buy when others are fearful" did not work in crypto. On BTC the contrarian bot made -44.2% vs +408.6% for holding. The opposite did: holding only while the index shows greed made +1494.7% with a -38% max drawdown (hold: -77%), and still +1173.1% with the signal used a day late. Extreme greed was followed by +11.1% over 30 days, extreme fear by +3.1%.

Why it might work: the index is built largely from momentum and volatility, and crypto trends. Why to stay skeptical: one index, one asset class, ~9 years, and the edge is concentrated in a few big bull runs (see the 1st vs 2nd half columns). A strategy with three settings tested on two coins can still be luck.

_Not financial advice._