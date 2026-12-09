"""Calculate energy-per-atom and Cartesian force-component prediction errors."""
import argparse
import csv
import json
import math


def summarize(errors):
    if not errors or any(not math.isfinite(x) for x in errors):
        raise ValueError("Errors must be nonempty and finite")
    n = len(errors)
    return {"n": n, "MAE": sum(abs(x) for x in errors)/n,
            "RMSE": math.sqrt(sum(x*x for x in errors)/n), "bias": sum(errors)/n}


def evaluate(energies, forces):
    """Use matched reference/prediction rows, with identical atom ordering."""
    counts, e, seen, f = {}, [], set(), []
    for r in energies:
        frame = r["frame_id"]
        n = int(r["n_atoms"])
        if not frame or frame in counts or n <= 0:
            raise ValueError("Invalid or duplicate energy frame")
        counts[frame] = n
        e.append((float(r["pred_eV"])-float(r["ref_eV"]))/n*1000)
    for r in forces:
        frame, atom = r["frame_id"], int(r["atom_index"])
        key = (frame, atom)
        if frame not in counts or not 0 <= atom < counts[frame] or key in seen:
            raise ValueError("Invalid or duplicate force row")
        seen.add(key)
        f.extend(float(r[f"pred_f{a}"])-float(r[f"ref_f{a}"]) for a in "xyz")
    if len(seen) != sum(counts.values()):
        raise ValueError("Force rows do not cover all atoms in energy frames")
    return {"energy_meV_per_atom": summarize(e), "force_eV_per_A": summarize(f)}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("energy_csv")
    p.add_argument("force_csv")
    args = p.parse_args()
    with open(args.energy_csv, newline="") as ef, open(args.force_csv, newline="") as ff:
        print(json.dumps(evaluate(csv.DictReader(ef), csv.DictReader(ff)), indent=2))


if __name__ == "__main__":
    main()
