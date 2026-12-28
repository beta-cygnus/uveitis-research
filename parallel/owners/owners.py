"""Check four fixed specialists and the minimum transfers for a 16-step schedule."""
import argparse
from collections import Counter
import csv
from hashlib import sha256
import json
from pathlib import Path

SOURCE = Path(__file__).resolve().parents[2]/"tasks.csv"
ROLES = ("Lead", "Evidence", "Rodent", "Animal")
CHAIN = (4, 13, 15, 21, 23, 27, 35, 38, 40, 43, 29, 47, 49, 52, 54, 11)
PIN = "c694ed245cf1e08ed87067bf9540b92436bda7cb709950e9fb2b97e5b82be785"


def require(ok, message):
    if not ok:
        raise ValueError(message)


def load(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    index = {r["id"]:r for r in rows}
    require(len(index) == len(rows), "Duplicate identifier")
    keys = {f"Y{i:02d}" for i in range(1,58)}
    require(keys <= index.keys(), "Missing task")
    projection = sorted((k,index[k]["owner"],sorted(index[k]["requires"].split())) for k in keys)
    raw = json.dumps(projection, separators=(",",":")).encode()
    require(sha256(raw).hexdigest() == PIN, "Published owners or prerequisites changed")
    owners, deps = {}, {}
    for key, role, parents in projection:
        require(all(p in index and index[p]["status"] == "done" for p in parents if p not in keys),
                "Earlier work unavailable")
        i = int(key[1:])
        owners[i] = role
        deps[i] = {int(p[1:]) for p in parents if p in keys}
    return owners, deps


def witness(transfers):
    """Columns in ROLES order. A zero means an unused specialist at that step."""
    require(transfers in (0,1,2), "Expected a transfer budget of zero, one or two")
    give = (6,10)[:transfers]
    lead = [i for i in (1,16,22,24,28,5,36,42,6,7,43,29,10,50,49,9,54,11) if i not in give]
    schedule = [[i,0,0,0] for i in lead]

    def put(step, col, task):
        require(schedule[step-1][col] == 0, "Double booking")
        schedule[step-1][col] = task

    for col, prefix in enumerate(((4,13,15,21,23,27,35,38,40),
                                 (2,12,18,19,25,32,33,41),
                                 (3,14,17,20,26,31,34,39,45,30)), 1):
        for step, task in enumerate(prefix, 1):
            put(step, col, task)
    for task, step in zip(give, (9,12)):
        put(step, 2, task)
    for step, task in ((10,37),(11,44),(13,46)):
        put(step, 2, task)
    put(11, 1, 8)
    put(12, 1, 48)
    put(lead.index(29)+2, 3, 47)  # next step, converting zero-based index to one-based
    put(lead.index(50)+2, 1, 51)
    put(lead.index(49)+2, 2, 52)
    put(lead.index(49)+2, 1, 53)
    for col, task in enumerate((55,56,57),1):
        put(lead.index(54)+1, col, task)
    return schedule


def certify(rows, owners, deps, budget):
    """A matching lower bound and feasible schedule prove optimality without a search."""
    require(all(a in deps[b] for a,b in zip(CHAIN, CHAIN[1:])), "Broken dependency chain")
    assigned, time = {}, {}
    for step, row in enumerate(rows,1):
        require(len(row)==len(ROLES), "Wrong capacity")
        for role, task in zip(ROLES, row):
            if task:
                require(task in owners and task not in time, "Duplicate or unknown task")
                time[task], assigned[task] = step, role
    require(time.keys() == owners.keys() == deps.keys(), "Incomplete schedule")
    require(all(time[p] < time[i] for i in deps for p in deps[i]), "Prerequisite not ready")
    changes = sorted(i for i in time if assigned[i]!=owners[i])
    require(len(changes) <= budget, "Transfer budget exceeded")
    load = max(Counter(owners.values()).values())
    bound = max(len(CHAIN), load-budget)
    require(len(rows) == bound, "Witness did not attain the lower bound")
    return bound, changes


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--tasks", type=Path, default=SOURCE)
    p.add_argument("--show", action="store_true", help="print all three schedules")
    args = p.parse_args()
    owners, deps = load(args.tasks)
    print("Original specialist loads", dict(Counter(owners.values())))
    for k in range(3):
        rows = witness(k)
        steps, moved = certify(rows, owners, deps, k)
        print(f"{k} transfers, minimum {steps} steps, moved", *[f"Y{i:02d}" for i in moved])
        if args.show:
            print("Step", *ROLES)
            for j,row in enumerate(rows,1):
                print(j, *(f"Y{i:02d}" if i else "-" for i in row))
    print("PASS Three matching lower bounds and valid schedules on 57 unit tasks.")


if __name__ == "__main__":
    main()
