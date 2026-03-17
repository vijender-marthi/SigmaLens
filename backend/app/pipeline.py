import math

import numpy as np
import pandas as pd


def run_pipeline(df: pd.DataFrame) -> dict:
    numeric_columns = [col for col in df.columns if pd.api.types.is_numeric_dtype(df[col])]
    profile = {
        "columns": [{"name": col, "dtype": str(df[col].dtype)} for col in df.columns],
        "null_counts": {col: int(df[col].isna().sum()) for col in df.columns},
        "numeric_columns": numeric_columns,
        "row_count": int(len(df)),
    }

    kpis = []
    for col in numeric_columns:
        series = pd.to_numeric(df[col], errors="coerce").dropna()
        if series.empty:
            continue
        kpis.append(
            {
                "metric": col,
                "mean": float(series.mean()),
                "median": float(series.median()),
                "p95": float(series.quantile(0.95)),
            }
        )

    anomalies = []
    for col in numeric_columns:
        series = pd.to_numeric(df[col], errors="coerce")
        valid = series.dropna()
        if valid.empty:
            continue
        std = valid.std()
        if math.isclose(std, 0.0):
            continue
        z = ((series - valid.mean()) / std).abs()
        outlier_idx = z[z > 3].index.tolist()
        for idx in outlier_idx:
            anomalies.append(
                {
                    "row_index": int(idx),
                    "metric": col,
                    "value": float(series.iloc[idx]),
                    "score": float(z.iloc[idx]),
                }
            )

    forecast = []
    if numeric_columns:
        first_col = numeric_columns[0]
        y = pd.to_numeric(df[first_col], errors="coerce").dropna().values
        if len(y) >= 2:
            x = np.arange(len(y))
            slope, intercept = np.polyfit(x, y, 1)
            next_steps = 5
            for step in range(next_steps):
                xi = len(y) + step
                forecast.append(
                    {
                        "step": step + 1,
                        "metric": first_col,
                        "predicted_value": float(slope * xi + intercept),
                    }
                )

    summary = (
        f"Profiled {len(df)} rows and {len(df.columns)} columns. "
        f"Detected {len(kpis)} KPI candidates, {len(anomalies)} anomalies, and generated {len(forecast)} forecast points."
    )

    return {
        "profile": profile,
        "kpis": kpis,
        "anomalies": anomalies,
        "forecast": forecast,
        "summary": summary,
    }
