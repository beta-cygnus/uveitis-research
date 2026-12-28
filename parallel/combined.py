"""Certify seven minimum schedules for the 57 Y tasks and the eight Z tasks."""
import argparse
import csv
from math import ceil
import dag
from dag import require
from owners import owners

Y = {f"Y{i:02d}" for i in range(1, 58)}
Z = {f"Z{i}" for i in range(1, 9)}
TAIL = ("Z1", "Z5", "Z6", "Z8")
# Columns are Lead, Evidence, Rodent, Animal.
SPECIALIST_TAIL = [("Z1", "Z3", "Z2", "Z4"), ("Z5", "", "", "Z7"),
                   ("", "Z6", "", ""), ("Z8", "", "", "")]


def read(source):
    """Check separation before adding the two phase-specific lower bounds."""
    with source.open(encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    all_rows = {r["id"]: r for r in rows}
    require(len(rows) == len(all_rows), "Duplicate ID")
    edges, before, roles = {}, {}, {}
    for key, row in all_rows.items():
        if not key.startswith(("Y", "Z")):
            continue
        parents = set(row["requires"].split())
        require(all(p in all_rows and all_rows[p]["status"] == "done" for p in parents - Y - Z),
                "Unavailable earlier prerequisite")
        edges[key] = parents & (Y | Z)
        require(edges[key] <= before.keys(), "Register is cyclic or not topologically ordered")
        before[key] = edges[key].union(*(before[p] for p in edges[key]))
        roles[key] = row["owner"]
    require(edges.keys() == Y | Z, "Scope has changed")
    require(before["Y11"] == Y - {"Y11"}, "Y11 does not close Y")
    require(all("Y11" in before[k] for k in Z), "Z may overlap Y")
    require(before["Z8"] == (Y | Z) - {"Z8"}, "Z8 does not close Z")
    require(all(a in edges[b] for a, b in zip(("Y11",) + TAIL, TAIL)), "Broken Z chain")
    return edges, roles


def verify(rows, edges, roles, capacity, bound, transfers=None):
    """Recheck the complete schedules, including edges crossing the join."""
    times, moved = {}, set()
    for step, batch in enumerate(rows, 1):
        require(0 < len(batch) <= capacity and any(batch), "Bad batch")
        if transfers is not None:
            require(len(batch) == len(owners.ROLES) == capacity, "Missing role column")
        for j, key in enumerate(batch):
            if not key:
                continue
            require(key in edges and key not in times, "Unknown or repeated task")
            times[key] = step
            if transfers is not None and roles[key] != owners.ROLES[j]:
                moved.add(key)
    require(times.keys() == edges.keys(), "Incomplete schedule")
    require(all(times[p] < times[k] for k in edges for p in edges[k]), "Dependency violation")
    require(transfers is None or moved == transfers, "Unexpected change of owner")
    require(len(rows) == bound, "Schedule misses the lower bound")


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--show", action="store_true", help="print all schedules, including idle slots")
    show = cli.parse_args().show
    source = dag.ROOT / "tasks.csv"
    edges, roles = read(source)
    ydeps, _, chain = dag.graph(source)
    yowners, yparents = owners.load(source)
    zdeps = {k: parents & Z for k, parents in edges.items() if k in Z}
    require(chain[-1] == "Y11" and len(chain) == 16, "Expected depth of Y")
    print("Strict chain:", *chain, *TAIL)
    print("Case workers Y_steps Z_steps total idle")
    for n in range(1, 5):
        pooled = dag.solve(ydeps, chain, n) + dag.solve(zdeps, TAIL, n)
        y = max(len(chain), 1 + ceil((len(Y) - 1) / n))
        z = max(len(TAIL), 1 + ceil((len(Z) - 1) / n))
        verify(pooled, edges, roles, n, y + z)
        print("pooled", n, y, z, y + z, n * (y + z) - len(edges))
        if show:
            for i, batch in enumerate(pooled, 1):
                print(i, *batch, *(["-"] * (n - len(batch))))
    if show:
        print("Specialist columns:", *owners.ROLES)
    for k in range(3):
        prefix = owners.witness(k)
        y, moved = owners.certify(prefix, yowners, yparents, k)
        rows = [[f"Y{i:02d}" if i else "" for i in batch] for batch in prefix] + SPECIALIST_TAIL
        changes = {f"Y{i:02d}" for i in moved}
        verify(rows, edges, roles, 4, y + len(TAIL), changes)
        print(f"transfers={k}", 4, y, len(TAIL), len(rows), 4 * len(rows) - len(edges),
              *sorted(changes))
        if show:
            for i, batch in enumerate(rows, 1):
                print(i, *(key or "-" for key in batch))
    print("PASS Seven matching lower bounds and feasible schedules on 65 equal-duration tasks.")


if __name__ == "__main__":
    main()
