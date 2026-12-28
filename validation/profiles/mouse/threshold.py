"""Retrospective matched-threshold comparison. Reads only three local tables."""
import argparse
import csv
from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations
from pathlib import Path


def check(ok, what):
    if not ok:
        raise ValueError(what)


def rows(base, name):
    with (base / name).open(encoding="ascii", newline="") as f:
        return list(csv.DictReader(f))


def limit(u, v):
    """Minimum error per observation for admitting a nondecreasing pair."""
    return max(F(0), (u - v) / (u + v))


def need(*sequence):
    return max(limit(u, v) for u, v in combinations(sequence, 2))


def animals(eyes):
    return {key[:2] for key in eyes}


def size(eyes):
    return len(eyes), len(animals(eyes))


def audit(base):
    text = (base / "profiles.csv").read_text(encoding="ascii")
    check(sha256(text.encode("ascii")).hexdigest() ==
          "9380eb1b34c9ca46270b04cef24a720cc6488ab020569e25260fc70e003ca203",
          "Changed input data")
    data = {(r["panel"], r["rank"], r["side"]):
            tuple(F(r["dark_" + k]) for k in ("-3.7", "-2.7", "-1.7", "-0.7", "0.3"))
            for r in rows(base, "profiles.csv") if r["panel"] != "Mdx52"}
    check(size(data) == (120, 60), "Current cohort")
    summary = {(r["split"], int(r["error_percent"])): r for r in rows(base, "detection.csv")
               if r["panel"] == "current"}
    order = {(r["split"], int(r["error_percent"])): r for r in rows(base, "orders.csv")
             if r["panel"] == "current" and r["scale"] == "1"}
    print("split,error_pct,eligible,drop20,bright,dim,both_pairs,nominal,unrestricted (eyes/mice)")
    answers = {}
    exceptions = []
    for i, name in enumerate(("lower", "upper")):
        tests = {}
        for key, values in data.items():
            a, b, c, d = values[i:i+4]
            initial = need(a, b, c, d)
            y, z = F(3, 4)*b, F(3, 4)*d
            forward, reverse = need(a, y, c, z), need(y, a, z, c)
            bright, dim, cross = limit(c, z), limit(a, y), limit(a, z)
            if i == 0:
                check(dim == cross == 0 and max(initial, forward) == max(initial, bright),
                      "Another primary constraint can bind")
                start = max(initial, reverse)
                if start < bright:
                    exceptions.append((start, bright))
            tests[key] = initial, z*5 <= c*4, bright, dim, cross, forward, reverse
        for pct in (0, 5, 10, 20):
            e = F(pct, 100)
            active = {k: t for k, t in tests.items() if t[0] <= e}
            pool = set(active)
            peak = {k for k, t in active.items() if t[1]}
            bright, dim, cross, nominal, reverse = (
                {k for k, t in active.items() if t[j] > e} for j in range(2, 7))
            wide = nominal & reverse
            check(not cross and nominal == (bright | dim), "Cross or other constraint")
            if i == 0:
                check(bright == nominal == wide, "Primary eye sets differ on grid")
            r, o = summary[name, pct], order[name, pct]
            check(int(o["forward"]) + int(o["both"]) == len(pool) == int(r["eligible_eyes"])
                  and len(animals(pool)) == 60 - int(r["mice_none_eligible"]), "Roster mismatch")
            for label, hits in (("either", wide), ("peak", peak), ("nominal", nominal)):
                count = sum(int(r[label + suffix]) for suffix in
                            ("_mice_1", "_mice_2", "_single_eye_hits"))
                check(size(hits) == (int(r[label + "_eyes"]), count), "Detection mismatch")
            sets = (pool, peak, bright, dim, bright & dim, nominal, wide)
            answers[name, pct] = tuple(size(s) for s in sets)
            print(name, pct, *(f"{n}/{m}" for n, m in answers[name, pct]), sep=",")
            if pct == 10 and i == 0:
                check(peak < bright and size(bright - peak) == (18, 17)
                      and len(animals(bright) - animals(peak)) == 11, "Additional detections")
            if pct == 5 and i == 1:
                check(wide == (dim - bright) & reverse, "Upper survivors")
    check(answers["lower", 10] == ((119,60),(27,20),(45,31),(0,0),(0,0),(45,31),(45,31)),
          "Primary comparison")
    check(answers["upper", 10] == ((119,60),(0,0),(0,0),(4,2),(0,0),(4,2),(0,0)),
          "Upper comparison")
    check(len(exceptions) == 2, "Unexpected off-grid exceptions")
    print("Primary reverse rescue intervals in percent, rounded, left endpoint included")
    for lo, hi in sorted(exceptions):
        print(f"[{float(lo)*100:.4f}, {float(hi)*100:.4f})")
    print("PASS matched thresholds and mouse counts")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base", type=Path, default=Path(__file__).resolve().parent)
    audit(parser.parse_args().base)
