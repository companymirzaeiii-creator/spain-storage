# How much does advance price information matter for storage?

A hypothetical 1 MW / 4 MWh battery earned a modeled **€12,718.50 gross margin** on 2018 Spanish electricity prices when scheduled using day-ahead prices. Perfect knowledge of realized prices raised the upper bound to €17,519.05. The day-ahead plan lost money on 44 days.

![Gross margins by storage capacity](results.png)

| Capacity | Day-ahead schedule | Perfect information | Loss days |
|---|---:|---:|---:|
| 1 MWh | €3,988.37 | €5,618.67 | 44 |
| 2 MWh | €7,519.59 | €10,469.12 | 40 |
| 4 MWh | €12,718.50 | €17,519.05 | 44 |

## Model and benchmark

The source contains 35,064 hourly records. The study selects all 8,760 hours of 2018 in Europe/Madrid, preserving 23- and 25-hour days. For each local day and capacity, SciPy HiGHS solves two linear programs.

Maximize the sum of hourly price times net discharge. Stored energy increases by 0.95 times charging and decreases by discharging divided by 0.95. Each flow is bounded by 1 MW. Energy stays within capacity and starts and ends each day at zero.

The first schedule uses only the source's day-ahead prices. The second uses actual prices as an upper bound. Both schedules are scored at actual prices under a simplified single-price settlement assumption. The code checks energy balance and verifies the upper bound for every comparison.

These are historical prices applied to simulated equipment. Daily resets prevent overnight carryover. Fees, degradation, capital costs and market-specific settlement rules are excluded. The gap measures the value of information within this model.

## Reproduce

[Source dataset on Kaggle](https://www.kaggle.com/datasets/nicholasjhana/energy-consumption-generation-prices-and-weather). The first run downloads the public archive and checks its SHA-256 digest against the analyzed snapshot. Raw data stays local. Run from the repository root in a fresh Python 3.13 environment.

    python -m pip install -r requirements.txt
    python analysis.py

The script checks its assumptions and regenerates [the results table](results.csv) and chart. The archive digest is in [dataset.py](dataset.py).
