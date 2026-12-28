"""Reconstruct the two Auckland tables from compact graph readings. No image access."""
import argparse
import csv
from collections import Counter
from itertools import combinations_with_replacement, product
from math import sqrt
from pathlib import Path


HERE = Path(__file__).resolve().parent
# Measured M1 circle, M2 square paths. Reference week, plot origins and pixel scales.
PANELS = {
    "A3a": ("0003627477776", "0042336547455", 2, 530, 24.5, 531, 1.665),
    "A3b": ("0002446567888", "0033456677888", 2, 449.5, 25.75, 451, .6575),
    "A2d": ("0000102234445", "0002334335555", 3, 1011.5, 29.75, 1010, 298/600),
}


def check(ok, message):
    if not ok:
        raise ValueError(message)


def trace(panel, rows, strict, counts):
    """List connected paths per mouse, enforcing ownership of visible marks and edges."""
    def owner(token, week):
        digits, hue = token[:-1], token[-1]
        if token == "00K":  # A2d axis and overlapping baseline ink
            return 0
        if hue == "R":
            first = PANELS[panel][0]
            return 1 if digits == first[week:week+len(digits)] else 6
        return {"B": 2, "G": 3, "K": 4, "P": 5}[hue]
    nodes = [{int(x[0]): owner(x, t) for x in row["centres"].split()} for t, row in enumerate(rows)]
    edges = [{(int(x[0]), int(x[1])): owner(x, t) for x in row["outgoing"].split()}
             for t, row in enumerate(rows)]
    result = []
    for m in range(1, 7):
        paths = [()]
        for t, marks in enumerate(nodes):
            available = {g for g, who in marks.items() if not strict or who <= m}
            if m in marks.values():
                available &= {g for g, who in marks.items() if who == m}
            if m <= 2:
                available &= {int(PANELS[panel][m-1][t])}
            if strict and (panel, m, t) == ("A3b", 6, 2):
                available &= {2}  # red star fragment under green triangle
            if t:
                incoming = edges[t-1]
                visible = m in incoming.values()
                allowed = {k for k, who in incoming.items()
                           if (not strict or who <= m) and (not visible or who == m)}
            paths = [seq + (g,) for seq in paths for g in available
                     if not t or (seq[-1], g) in allowed]
        check(paths, "No supported path")
        result.append(sorted(paths))
        if not strict:
            for t, marks in enumerate(nodes):
                if m <= 2:
                    counts["anchor"] += 1
                elif m in marks.values():
                    counts["centre"] += 1
                elif m in edges[t].values() or (t and m in edges[t-1].values()):
                    counts["edge"] += 1
                else:
                    counts["ambiguous" if len({p[t] for p in paths}) > 1 else "connected"] += 1
    return result


def moments(panel, rows, tol=1.5, divisor=6):
    """Use independent group-graph coordinates only. Recover allowed sums and squares."""
    _, _, ref, by, bs, cy, cs = PANELS[panel]
    possible = {}
    for grades in combinations_with_replacement(range(9), 6):
        possible.setdefault(sum(grades), set()).add(sum(g*g for g in grades))
    totals = {}
    for t, row in enumerate(rows[ref:], ref):
        y = float(row["b_mean_y"])
        totals[t] = {s for s in possible if any(abs(by - bs*g - y) <= tol
                    for g in ((s+2)//6, (s+3)//6))}
    options = []
    for base in totals[ref] - {0}:
        candidate = {ref: {base}}
        for t, values in totals.items():
            c = rows[t]["c_marker_y"]
            expected = values if t != ref else {base}
            candidate[t] = {s for s in expected if not c or
                            abs(cy - cs*100*(s/base - 1) - float(c)) <= tol}
        if all(candidate.values()):
            options.append(candidate)
    check(len(options) == 1 and all(len(x) == 1 for x in options[0].values()), "Totals ambiguous")
    out = {}
    for t, (s,) in options[0].items():
        row = rows[t]
        top = float(row["b_upper_y"])
        half = ((float(row["b_lower_y"]) - top) / 2 if row["b_lower_y"]
                else float(row["b_mean_y"]) - top)
        out[t] = {(s, q) for q in possible[s]
                  if abs(bs*sqrt((6*q-s*s)/(6*divisor)) - half) <= tol}
    return out


def terminal_ok(traces):
    """Exact feasibility of six final grade-3 eyes with per-eye grades ≤3."""
    if any(max(seq) > 6 for seq in traces):
        return False
    counts = {0}
    for seq in traces:
        counts = {n + (r == 3) + (l == 3) for n in counts
                  for r, l in product(range(4), repeat=2) if r + l == seq[-1]}
    return 6 in counts


def flags(traces, rows, groups):
    def valid(column):
        return all(path[t] in set(map(int, row[column].split()[i].split("|")))
                   for t, row in enumerate(rows) for i, path in enumerate(traces))
    match = all((sum(seq[t] for seq in traces), sum(seq[t]**2 for seq in traces)) in values
                for t, values in groups.items())
    return valid("edge_sets"), valid("tip_sets"), match


def compare(path, rows):
    actual = list(csv.reader(path.read_text(encoding="ascii").splitlines()))
    check(actual == [list(map(str, row)) for row in rows], "Changed table: " + path.name)


def verify(base):
    with (HERE/"observations.csv").open(encoding="ascii", newline="") as f:
        observations = list(csv.DictReader(f))
    check(len(observations) == 39, "Unexpected input")
    paths = [["panel", "mouse", "path", "ordered"] + [f"w{i}" for i in range(13)]]
    readings = ["panel reading paths source_order second_edges second_tips moments nominated".split()]
    evidence, selected, retained = Counter(), {}, {}
    for panel in PANELS:
        rows = [r for r in observations if r["panel"] == panel]
        check([int(r["week"]) for r in rows] == list(range(13)), "Missing week")
        broad = trace(panel, rows, False, evidence)
        ordered = trace(panel, rows, True, evidence)
        for i, seqs in enumerate(broad):
            for j, seq in enumerate(seqs, 1):
                paths.append([panel, f"M{i+1}", j, int(seq in ordered[i]), *seq])
        groups = moments(panel, rows)
        check(all(len(v) == 1 for v in groups.values()), "Nonunique nominal moment")
        sample = moments(panel, rows, divisor=5)
        wider = moments(panel, rows, tol=3)
        evidence["sample_SD_fails"] += sum(not s for s in sample.values())
        evidence["wide_ambiguity"] += sum(len(s)>1 for s in wider.values())
        retained[panel] = []
        for j, seqs in enumerate(product(*broad), 1):
            indexes = "|".join(str(broad[i].index(seq)+1) for i, seq in enumerate(seqs))
            order = all(seq in ordered[i] for i, seq in enumerate(seqs))
            edges, tips, match = flags(seqs, rows, groups)
            check(flags(seqs, rows, wider)[2] == match, "Wider tolerance changes an admissible reading")
            check(not flags(seqs, rows, sample)[2], "Sample SD compatible")
            choice = order and tips and match
            readings.append([panel, j, indexes, *map(int, (order, edges, tips, match, choice))])
            if choice:
                check(panel not in selected, "Multiple nominations")
                selected[panel] = seqs
            if panel != "A2d" or terminal_ok(seqs):
                retained[panel].append(seqs)
    compare(base/"paths.csv", paths)
    compare(base/"readings.csv", readings)
    check(evidence == dict(anchor=78, centre=57, edge=50, connected=40, ambiguous=9,
                           sample_SD_fails=18, wide_ambiguity=9), "Evidence changed")
    check([len(retained[p]) for p in PANELS] == [1,16,6], "Terminal limits")
    check(all(selected[p] in retained[p] for p in PANELS), "Selected path outside limits")
    v = selected["A3a"]
    falls = {(i,t) for i, x in enumerate(v) for t in range(1,12) if x[t] > x[t+1]}
    check(len(falls) == 23, "Vitreous count")
    for panel, expected in [("A2d", (7,18,6,8)), ("A3b", (5,28,4,6))]:
        def rises(seqs):
            return {(i,t) for i, x in enumerate(seqs) for t in range(1,12) if x[t] < x[t+1]}
        x = rises(selected[panel])
        counts = [len(rises(z) & falls) for z in retained[panel]]
        check((len(x & falls),len(x - falls),min(counts),max(counts)) == expected, "Rise counts")
    print("Verified 27 paths, 25 reading rows, 32 conditional moment pairs and 96 retained combinations.")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--base", type=Path, default=HERE, help="directory with paths.csv and readings.csv")
    verify(cli.parse_args().base)
