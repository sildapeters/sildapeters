"""Estimate self-diffusivity from a precomputed ensemble-averaged MSD."""
import argparse
import csv
import json
import math
from statistics import linear_regression


def estimate(rows, start, stop, dimension=3):
    """Fit MSD (angstrom squared) versus lag time (ps) with a free intercept."""
    if dimension not in (1, 2, 3) or not math.isfinite(start) or not math.isfinite(stop) or start >= stop:
        raise ValueError("Invalid dimension or fit window")
    if any(not math.isfinite(t) or not math.isfinite(m) or t < 0 or m < 0 for t, m in rows):
        raise ValueError("MSD data must be finite and nonnegative")
    if any(b[0] <= a[0] for a, b in zip(rows, rows[1:])):
        raise ValueError("Lag times must be strictly increasing")
    selected = [(t, m) for t, m in rows if start <= t <= stop]
    if len(selected) < 3:
        raise ValueError("Fit window must contain at least three points")
    t, msd = zip(*selected)
    fit = linear_regression(t, msd)
    if fit.slope <= 0:
        raise ValueError("Nonpositive slope; inspect the selected diffusive regime")
    mean = sum(msd) / len(msd)
    sst = sum((m - mean)**2 for m in msd)
    sse = sum((m - fit.intercept - fit.slope*x)**2 for x, m in selected)
    return {"dimension": dimension, "n_points": len(selected),
            "fit_start_ps": t[0], "fit_end_ps": t[-1],
            "slope_A2_per_ps": fit.slope, "intercept_A2": fit.intercept,
            "r_squared": 1 - sse/sst, "D_m2_per_s": fit.slope/(2*dimension)*1e-8}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("csv_file", help="Columns: time_ps, msd_A2")
    p.add_argument("--start", type=float, required=True)
    p.add_argument("--stop", type=float, required=True)
    p.add_argument("--dimension", type=int, choices=(1, 2, 3), default=3)
    args = p.parse_args()
    with open(args.csv_file, newline="") as f:
        rows = [(float(r["time_ps"]), float(r["msd_A2"])) for r in csv.DictReader(f)]
    print(json.dumps(estimate(rows, args.start, args.stop, args.dimension), indent=2))


if __name__ == "__main__":
    main()
