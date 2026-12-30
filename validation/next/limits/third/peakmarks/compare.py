"""Compare signed peak changes within one archived exam to a conditional error allowance."""
from argparse import ArgumentParser
from csv import DictReader
from fractions import Fraction as Q
from pathlib import Path
from statistics import mean
import sys

HERE = Path(__file__).resolve().parent
LOW, HIGH = Q("3.1514529"), Q("3.1514579")
TRIALS = {5:4, 6:4, 9:3, 10:3}


def require(ok, label):
    if not ok:
        raise ValueError(label)


def derive(source):
    from markers import archive
    table = ["rec,omitted,early_uv,stored_uv,late_uv"]
    for rec, a, b, samples in archive(source):
        if rec not in TRIALS:
            continue
        n = len(samples)
        require(n == TRIALS[rec], "Trial count")
        for omission in range(n+1):
            included = [row for i, row in enumerate(samples, 1) if i != omission]
            ref = mean(x for row in included for x in row[:100])
            signed = [mean(row[b+t] for row in included)-ref for t in (-1, 0, 1)]
            # The stored trough cancels from b minus a on the same average.
            av = mean(row[a] for row in included)
            require(signed[1] == mean(row[b]-row[a] for row in included)-(ref-av),
                    "Reference definition")
            row = [str(rec), str(omission), *(f"{float(x):.10f}" for x in signed)]
            table.append(",".join(row))
    return "\n".join(table)+"\n"


def read(f):
    with f.open(encoding="ascii", newline="") as src:
        return list(DictReader(src))


def radius(xs):
    return (max(xs)-min(xs))/2


def main():
    cli = ArgumentParser()
    cli.add_argument("--source", type=Path, help="Optional Lindner supplement 1 ZIP or ERG.rda")
    root = next((p for p in HERE.parents if (p/"validation/next/limits").is_dir()), Path.cwd())
    cli.add_argument("--root", type=Path, default=root)
    args = cli.parse_args()
    marker = args.root / "validation/next/limits/markers"
    sys.path.insert(0, str(marker))
    local = HERE / "choices.csv"
    if args.source:
        require(derive(args.source) == local.read_text(encoding="ascii"), "Waveform replay")
    existing = {(int(r["rec"]), int(r["shift_samples"])):Q(r["delta_D_uv"])
                for r in read(marker/"peak.csv")}
    records = read(local)
    require([(int(r["rec"]), int(r["omitted"])) for r in records] ==
            [(rec, k) for rec, n in TRIALS.items() for k in range(n+1)], "Deletion list")
    print("record  stored   earlier_delta  later_delta  local_delta  fixed_radius  local_radius")
    for rec, n in TRIALS.items():
        block = [tuple(Q(r[k+"_uv"]) for k in ("early","stored","late"))
                 for r in records if int(r["rec"]) == rec]
        full, leave = block[0], block[1:]
        for col in range(3):
            require(abs(mean(r[col] for r in leave)-full[col]) < Q(1, 10**9), "Deletion mean")
        early, stored, late = full
        for t in (-1, 1):
            require(abs(full[1+t]-stored-existing[rec, t]) < Q(1, 10**9), "Marker replay")
        fixed = radius([r[1] for r in leave])
        local_max = radius([max(r) for r in leave])
        require(max(abs(early-stored), max(full)-stored) < LOW, "Early or local choice")
        require(min((r[1]-r[2])/2 for r in block) > HIGH, "Later sample")
        require(fixed > HIGH and (local_max < LOW if rec == 5 else local_max > HIGH),
                "Omission sensitivity")
        print(rec, *(f"{float(x):.6f}" for x in
                     (stored, early-stored, late-stored, max(full)-stored, fixed, local_max)))
    print("PASS four channels and fourteen leave-one-out averages")


if __name__ == "__main__":
    main()
