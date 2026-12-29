import numpy as np
import pandas as pd
from scipy.optimize import linprog
from dataset import dataset


def dispatch(prices, capacity):
    # One-hour steps, 1 MW power limit. Variables: charge, discharge, stored energy.
    unit = np.eye(len(prices))
    balance = np.column_stack((-0.95 * unit, unit / 0.95, unit - np.eye(len(prices), k=-1)))
    result = linprog(np.r_[prices, -prices, np.zeros(len(prices))],
                     A_eq=balance, b_eq=np.zeros(len(prices)),
                     bounds=[(0, 1)] * (2 * len(prices)) +
                            [(0, capacity)] * (len(prices) - 1) + [(0, 0)])
    if not result.success:
        raise RuntimeError(result.message)
    charge, discharge, energy = np.split(result.x, 3)
    np.testing.assert_allclose(energy, np.cumsum(.95 * charge - discharge / .95), atol=1e-7)
    assert abs(energy[-1]) < 1e-7 and np.max(charge * discharge) < 1e-7
    return discharge - charge


with dataset() as archive:
    data = pd.read_csv(archive.open("energy_dataset.csv"))
data.index = pd.to_datetime(data.time, utc=True).dt.tz_convert("Europe/Madrid")
prices = data.loc["2018", ["price day ahead", "price actual"]]
assert prices.index.is_unique and prices.notna().all().all() and prices.min().min() > 0
assert (prices.index.to_series().diff().dropna() == pd.Timedelta(hours=1)).all()
records = []
for date, day in prices.groupby(prices.index.date):
    forecast, actual = day.to_numpy().T
    for capacity in (1, 2, 4):
        planned = dispatch(forecast, capacity) @ actual
        upper = dispatch(actual, capacity) @ actual
        assert planned <= upper + 1e-6 and upper >= -1e-6
        records.append((date, capacity, planned, upper))
results = pd.DataFrame(records, columns=["date", "MWh", "day_ahead_plan", "perfect_information"])
results.to_csv("results.csv", index=False)
print(len(data), len(prices), results.groupby("MWh").sum(numeric_only=True))
chart = results.groupby("MWh").sum(numeric_only=True).plot.bar(
    figsize=(9, 5), rot=0, color=["#156582", "#e38144"])
chart.set(title="Spanish electricity prices | 2018", ylabel="Gross modeled margin (EUR)",
          xlabel="Storage capacity (MWh) at 1 MW")
chart.legend(["Day-ahead plan", "Perfect information"])
chart.figure.savefig("results.png", dpi=150, bbox_inches="tight")
