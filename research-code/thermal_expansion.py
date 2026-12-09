"""Estimate volumetric thermal expansion from temperature-averaged volumes."""
import argparse
import csv
import json
import math
from statistics import linear_regression


def estimate(rows, start, stop):
    """Fit ln(V / V_ref) versus T in a user-selected single-phase window."""
    if not math.isfinite(start) or not math.isfinite(stop) or start >= stop:
        raise ValueError("Invalid fit window")
    if any(not math.isfinite(t) or not math.isfinite(v) or t <= 0 or v <= 0 for t, v in rows):
        raise ValueError("Temperatures and volumes must be finite and positive")
    selected = sorted((t, v) for t, v in rows if start <= t <= stop)
    if len(selected) < 3 or len({t for t, _ in selected}) != len(selected):
        raise ValueError("Use at least three distinct temperature averages")
    t, v = zip(*selected)
    y = [math.log(x/v[0]) for x in v]
    fit = linear_regression(t, y)
    mean = sum(y)/len(y)
    sst = sum((x-mean)**2 for x in y)
    sse = sum((z-fit.intercept-fit.slope*x)**2 for x, z in zip(t,y))
    return {"n_points": len(t), "fit_start_K": t[0], "fit_end_K": t[-1],
            "alpha_V_per_K": fit.slope, "alpha_V_micro_per_K": fit.slope*1e6,
            "r_squared": 1-sse/sst if sst else None}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("csv_file", help="Columns: temperature_K, volume_A3")
    p.add_argument("--start", type=float, required=True)
    p.add_argument("--stop", type=float, required=True)
    args = p.parse_args()
    with open(args.csv_file, newline="") as f:
        rows = [(float(r["temperature_K"]), float(r["volume_A3"])) for r in csv.DictReader(f)]
    print(json.dumps(estimate(rows, args.start, args.stop), indent=2))


if __name__ == "__main__":
    main()
