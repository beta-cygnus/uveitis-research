"""Post hoc command-duration diagnostics. No simulations or fit changes."""
import argparse
import json
from pathlib import Path
from statistics import median
import timing


def diagnose(data):
    tasks = [t for b in data["blocks"] for t in b]
    batches = [[t for t in tasks if t["workers"] == w] for w in (1, 2, 4)]
    t1, t2, t4 = [median(t["wall_ns"] for t in group) / 1e9 for group in batches]
    floor = 2 * t2 - t1
    prediction = (3 * t2 - t1) / 2
    print(f"Post hoc: implied floor {floor:.4f} s, T4 {t4:.4f} s")
    print(f"Linear extrapolation in 1/n: {prediction:.4f} s, error {(prediction-t4)/t4:+.2%}")
    elapsed = [median(d for t in group for d in t["case_ns"]) / 1e9 for group in batches]
    for w, group, duration in zip((1, 2, 4), batches, elapsed):
        occupied = median(sum(t["case_ns"]) / (w*t["wall_ns"]) for t in group)
        print(f"{w} worker(s): median case wall {duration:.4f} s, "
              f"median slot occupancy {occupied:.2%}")
    print(f"Median command time ratios 2/1 and 4/2: {elapsed[1]/elapsed[0]:.4f}, "
          f"{elapsed[2]/elapsed[1]:.4f}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=timing.HERE.parent)
    parser.add_argument("--check", type=Path, default=timing.HERE / "observed.json")
    args = parser.parse_args()
    record = json.loads(args.check.read_text(encoding="ascii"))
    timing.validate(args.root.resolve(), record)
    diagnose(record)
