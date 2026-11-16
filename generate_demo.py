"""Generuje syntetyczny CSV, NIE oficjalny zbiór od prowadzącej."""
from pathlib import Path
import numpy as np
import pandas as pd

rng = np.random.default_rng(2026)
n = 220
income = rng.lognormal(mean=1.2, sigma=.43, size=n)
house = (income * .65 + rng.normal(.8, .9, n)).clip(.4, 5.0)
frame = pd.DataFrame({
    'MedInc': np.round(income, 2),
    'MedHouseVal': np.round(house, 2),
    'HouseAge': rng.integers(1, 53, size=n).astype(float),
    'Region': rng.choice(['North', 'South', 'East', 'West'], size=n),
})
frame.loc[[4, 16, 33, 80], 'MedInc'] = np.nan
frame.loc[[13, 44], 'Region'] = None
frame.loc[[27, 75], 'MedHouseVal'] = np.nan
frame.loc[18, 'MedInc'] = 95.0    # celowy outlier
frame.loc[90, 'HouseAge'] = 300.0  # wartość poza realistycznym zakresem
frame = pd.concat([frame, frame.iloc[[1, 7, 50]]], ignore_index=True)
path = Path(__file__).parent / 'data' / 'demo_housing.csv'
path.parent.mkdir(exist_ok=True)
frame.to_csv(path, index=False, encoding='utf-8-sig')
print(f'Zapisano {path}: {len(frame)} wierszy')
