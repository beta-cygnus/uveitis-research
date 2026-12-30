"""Exact finite field-selection stress test on the pinned ARVO teaching CSV."""
from argparse import ArgumentParser
from collections import Counter
from csv import DictReader
from fractions import Fraction
from hashlib import sha256
from io import StringIO
from itertools import combinations
from pathlib import Path


def need(ok, msg):
    if not ok:
        raise ValueError(msg)


def roster(path):
    data = path.read_bytes().replace(b"\r\n", b"\n").rstrip(b"\n")+b"\n"
    need(sha256(data).hexdigest() ==
         "658b0a62c1959bd7ba306ad0d929fe16e6e72b605bea6c098904f1c904ed0ae2",
         "Expected the ARVO workshop CSV linked in README.md")
    names = "Superior Temporal Inferior Nasal Central Peripheral".split()
    eyes, batch, assignment = {}, {}, {}
    for r in DictReader(StringIO(data.decode("utf8"))):
        a, side, cond = r["Rat_ID"], r["Eye"], r["Eye_Assignment"]
        j = names.index(r["Retinal_Region"])
        need(r["Field_ID"] == "F"+str(j+1), "Field name")
        need(batch.setdefault(a, r["EAU_Induction_Batch"]) == r["EAU_Induction_Batch"], "Batch")
        need(assignment.setdefault((a, cond), side) == side, "Eye label")
        val = Fraction(r["Inflammatory_Cell_Count"])*10
        eye = eyes.setdefault((a, cond), {})
        need(j not in eye and val.denominator == 1, "Duplicate or scale")
        eye[j] = int(val)
    need(len(batch) == 12 and len(eyes) == 24 and all(len(d) == 6 for d in eyes.values()), "Roster")
    sides = Counter()
    for a in sorted(batch):
        t, c = (a, "Treatment"), (a, "Control")
        need({assignment[t], assignment[c]} == {"OD", "OS"}, "Pairing")
        sides[batch[a], assignment[t]] += 1
        yield batch[a], eyes[t], eyes[c]
    need(sides == {("Batch_A", "OD"): 4, ("Batch_A", "OS"): 2,
                   ("Batch_B", "OS"): 6}, "Laterality")


def scores(pair, minimum=1):
    # Input tenths multiplied by 60, the LCM of all allowed divisors 1 through 6.
    _, t, c = pair
    return {s: (sum(t[j] for j in s)*(60//k), sum(c[j] for j in s)*(60//k))
            for k in range(minimum, 7) for s in combinations(range(6), k)}


def subset_ranges(table, k, match):
    keys = [s for s in table[0] if len(s) == k]
    cases = [[d[s][0]-d[u][1] for d in table] for s in keys for u in ([s] if match else keys)]
    fixed = list(map(sum, cases))
    need(max(fixed) < 0, "Fixed region selection")
    return min(fixed), max(fixed), sum(map(min, zip(*cases))), sum(map(max, zip(*cases)))


def best_per_cost(table, match):
    # Retain at least four regions per eye. Count missing rows, one per eye and field.
    dp = {0: 0}
    for d in table:
        choices = {}
        keys = [s for s in d if len(s) >= 4]
        for s in keys:
            for u in ([s] if match else keys):
                cost = 12-len(s)-len(u)
                choices[cost] = max(choices.get(cost, -10**9), d[s][0]-d[u][1])
        new = {}
        for old, subtotal in dp.items():
            for cost, addition in choices.items():
                new[old+cost] = max(new.get(old+cost, -10**9), subtotal+addition)
        dp = new
    return dp


def main():
    cli = ArgumentParser()
    cli.add_argument("csv", type=Path)
    table = list(roster(cli.parse_args().csv))
    d = [scores(pair) for pair in table]
    scale = 600*len(table)
    full = [row[tuple(range(6))][0]-row[tuple(range(6))][1] for row in d]
    need(sum(full) == -42390 and sum(x < 0 for x in full) == 9, "Complete contrast")
    print("Complete", sum(full)/scale)
    for group in ("Batch_A", "Batch_B"):
        values = [x for x, row in zip(full, table) if row[0] == group]
        print(group, sum(values)/(600*len(values)))
    loo = [(sum(full)-x)/(600*11) for x in full]
    print("Leave one rat out", min(loo), max(loo))
    for match in (True, False):
        print("Matched regions" if match else "Unmatched allowed")
        print("k, fixed min/max, animal-specific min/max")
        for k in range(1, 7):
            row = subset_ranges(d, k, match)
            print(k, *(round(v/scale, 5) for v in row))
            if k in (4, 5):
                need(row[-1] == {(True,4): 9555, (True,5): -15792,
                                 (False,4): 37185, (False,5): -420}[match,k], "Upper bound")
        dp = best_per_cost(d, match)
        step = 2 if match else 1
        cost = min(n for n, result in dp.items() if result > 0)
        need((cost, dp[cost-step], dp[cost]) ==
             ((34, -1261, 245) if match else (16, -1161, 729)), "First positive")
        print("First reversal with at least four regions", cost, "missing rows",
              "previous and current upper bounds", dp[cost-step]/scale, dp[cost]/scale)


if __name__ == "__main__":
    main()
