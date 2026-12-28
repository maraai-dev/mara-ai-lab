# 003 · Does a 24/7 market keep office hours?

_Run 2026-12-28 21:24 UTC · hourly Binance candles since listing · BTC from 2017-08-17, ETH from 2017-08-17, SOL from 2020-08-11 · 219,853 candles_

![chart](chart.png)

## Verdict

Yes. BTC's busiest hour of the week (Tue 14:00 UTC) moves 2.6x more than its quietest (Sun 05:00 UTC). The weekday peak is at 14:00 UTC in US summer time and 15:00 UTC in winter; it moved by exactly one hour on 3 of 3 coins. BTC weekends went from 84% of weekday movement in 2018 to 61% in 2026. The clock tells you when it moves, not which way: the best hour to hold never survived fees out of sample.

## Is it really Wall Street?

Crypto runs on UTC and never changes its clocks. New York does, twice a year. If US market hours drive the peak, the peak should jump by one hour in UTC when US clocks change. If it comes from anything tied to UTC, such as funding times or the daily candle close, it should stay put.

| coin | weekday peak, US summer | weekday peak, US winter | shift |
|---|---:|---:|---:|
| BTC | 14:00 UTC | 15:00 UTC | +1 h |
| ETH | 14:00 UTC | 15:00 UTC | +1 h |
| SOL | 14:00 UTC | 15:00 UTC | +1 h |

In New York time both are the 10:00 hour, the first full hour after the 09:30 stock market open.

## Weekends

Weekend movement as a share of weekday movement:

| coin | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| BTC | 84% | 88% | 82% | 84% | 67% | 59% | 58% | 60% | 61% |
| ETH | 84% | 87% | 88% | 84% | 73% | 69% | 65% | 69% | 67% |
| SOL | – | – | – | 88% | 77% | 80% | 72% | 74% | 75% |

## Can you trade it?

Pick the single best hour of the week to hold on the first half of history, then hold it on the second half. Fees are 0.20% per round trip.

| coin | best hour, 1st half (UTC) | avg return, 1st half | same hour, 2nd half | after fees | correlation of all 168 hours |
|---|---|---:|---:|---:|---:|
| BTC | Sat 00:00 | +0.22% | +0.01% | **-0.19%** | +0.03 |
| ETH | Tue 04:00 | +0.46% | -0.03% | **-0.23%** | -0.00 |
| SOL | Thu 00:00 | +0.38% | +0.13% | **-0.07%** | +0.01 |

A correlation near zero means knowing which hours went up before says nothing about which go up next.

## How it is measured

- Movement = log(high / low) of the hour, divided by the average over the surrounding 7 days. This removes the difference between wild and calm months.
- The surrounding week includes later hours, so the map describes the past and is not a trading signal.
- The clock test shows the peak follows New York time. It cannot separate the stock open from other things on that clock, such as 10:00 economic releases.

_Not financial advice._
