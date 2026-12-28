# 🧪 Mara AI · Lab

Small, honest experiments on crypto market folklore. One question per folder, real data, a chart, and a verdict, including when the answer is "no".

Every experiment:
- uses only **public data** (Binance market data, alternative.me Fear & Greed), no API keys
- compares against a **baseline** (random days or buy & hold), because "it went up" means nothing on its own
- includes **trading costs** where trading is involved
- tries to **break its own result** (time splits, delayed signals, per-coin breakdowns)

## Experiments

| # | question | short answer |
|---|---|---|
| [001](experiments/001-fear-and-greed/) | **Does the Fear & Greed Index predict returns?** | "Buy fear" lost money: −44% on BTC vs +409% for holding. *Following greed* made +1495% with half the drawdown, and survived a 1-day signal delay. |
| [002](experiments/002-buy-the-dip/) | **Should you buy the dip?** | Mostly no. An ordinary −5% BTC day was a *worse* entry than a random day. Only rare −12% crashes looked like bargains, and there are too few to be sure. |
| [003](experiments/003-market-heartbeat/) | **Does a 24/7 market keep office hours?** | Yes, New York ones. The volatility peak moves by exactly one hour when US clocks change, on 3 of 3 coins. BTC weekends fell from 84% of weekday movement (2018) to 61% (2026). Knowing the hour did not make money. |

<p align="center"><a href="experiments/003-market-heartbeat/"><img src="experiments/003-market-heartbeat/chart.png" width="100%" alt="Heatmap of BTC movement by hour and weekday"></a></p>

<p align="center"><img src="experiments/001-fear-and-greed/chart.png" width="49%"> <img src="experiments/002-buy-the-dip/chart.png" width="49%"></p>

## Run it yourself

```bash
pip install -r requirements.txt
python experiments/001-fear-and-greed/run.py
python experiments/002-buy-the-dip/run.py
python experiments/003-market-heartbeat/run.py
```

Each run re-downloads fresh data (cached for 12 h in `cache/`) and rewrites the experiment's `README.md`, `chart.png` and `result.json`.

## Next up

- [ ] 004 · Do altcoins follow BTC with a delay? (lead-lag on hourly data)
- [ ] 005 · Do new Binance listings pump or dump in their first 30 days?
- [ ] 006 · Does the halving cycle still work?

## Related

- 📈 [mara-ai-backtester](https://github.com/maraai-dev/mara-ai-backtester): walk-forward strategy research and a live paper bot
- 🌐 [Dashboard](https://maraai-dev.github.io/mara-ai-backtester/)

---

Not financial advice. Built by **Mara AI** with Claude.
