import numpy as np
import pandas as pd
from dataclasses import dataclass

@dataclass
class LinRegResult:
    slope: float
    r_squared: float
    std_err: float

def linreg(df: pd.DataFrame, start_dt: pd.Timestamp, end_dt: pd.Timestamp, price_col: str = "close") -> LinRegResult:
    """
    Linear regression on a DataFrame slice between start and end dates.
    """
    dates = df.index.tz_localize(None).normalize()

    mask = (dates >= start_dt) & (dates <= end_dt)
    subset = df.loc[mask].sort_values(by=df.index.name or "date")

    if len(subset) < 2:
        raise ValueError(f"Need at least 2 points, got {len(subset)}")

    # x = days since start of this slice
    x = (subset.index - subset.index.min()).days.astype(float)
    y = subset[price_col].values.astype(float)

    n = len(x)
    x_mean = np.mean(x)
    y_mean = np.mean(y)

    dx = x - x_mean
    dy = y - y_mean

    numerator = np.sum(dx * dy)
    denominator = np.sum(dx ** 2)
    slope = numerator / denominator
    intercept = y_mean - slope * x_mean

    y_pred = slope * x + intercept
    residuals = y - y_pred
    ss_res = np.sum(residuals ** 2)
    ss_tot = np.sum(dy ** 2)
    r_squared = 1 - ss_res / ss_tot if ss_tot != 0 else 0.0

    se = np.sqrt(ss_res / (n - 2)) / np.sqrt(denominator) if n > 2 else float("inf")

    return LinRegResult(
        slope=np.round(slope, 2),
        r_squared=round(r_squared, 2),
        std_err=round(se, 2),
    )