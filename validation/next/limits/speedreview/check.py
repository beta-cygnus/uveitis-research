"""Independent unit-duration scheduling check. No third-party imports or writes."""
import csv
from fractions import Fraction
from functools import lru_cache
from itertools import combinations
from pathlib import Path
import sys


def need(ok, message):
    if not ok:
        raise ValueError(message)


def read_graph(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        rows = {r["id"]: r for r in csv.DictReader(stream)}
    tasks = {int(k[1:]): r for k, r in rows.items() if k.startswith("U")}
    need(set(tasks) == set(range(1, 20)), "Expected U01 through U19")
    need(tasks[1]["requires"] == "K09" and rows["K09"]["status"] == "done", "Check K09")
    deps = {k: {int(d[1:]) for d in r["requires"].split() if d.startswith("U")}
            for k, r in tasks.items()}
    for k, row in tasks.items():
        need(k == 1 or set(row["requires"].split()) == {f"U{d:02d}" for d in deps[k]},
             "Unexpected external prerequisite")
        need(deps[k] <= tasks.keys() - {k}, "Invalid prerequisite")
    owners = {k: r["owner"] for k, r in tasks.items()}
    need(owners[3] == owners[6] == "Lead" and owners[8] == "Methods", "Review owner labels")
    return deps, owners


def minimum(deps, owners, p):
    """Enumerate all legal nonempty stages, including stages with idle slots."""
    tasks = frozenset(deps)

    @lru_cache(None)
    def solve(done):
        if done == tasks:
            return 0
        ready = [k for k in tasks - done if deps[k] <= done]
        need(ready, "Cycle")
        return 1 + min(solve(done.union(group))
                       for n in range(1, min(p, len(ready)) + 1)
                       for group in combinations(ready, n)
                       if len({owners[k] for k in group}) == n)

    return solve(frozenset())


def witness(deps, owners, stages):
    done = set()
    for stage in stages:
        need(1 <= len(stage) <= 4, "Slot limit")
        need(len({owners[k] for k in stage}) == len(stage), "Owner collision")
        need(all(k not in done and deps[k] <= done for k in stage), "Precedence error")
        done.update(stage)
    need(done == deps.keys(), "Incomplete schedule")


def check(path):
    listed, recorded = read_graph(path)
    need(sum(map(len, listed.values())) == 36, "Expected 36 internal edges")
    previous = {k: set(v) for k, v in listed.items()}
    for earlier, later in ((4, 7), (8, 11), (18, 15)):
        previous[later].remove(earlier)
    held = [(1,), (2, 3, 4, 5), (6, 7, 14, 17), (8, 18),
            (11, 13, 19), (15, 16), (9, 10), (12,)]
    moved = [(1,), (3, 4, 5, 6), (2, 7, 8, 14), (11, 13, 17, 18),
             (15, 16, 19), (9, 10), (12,)]
    delegated = dict(recorded)
    delegated[6] = "Methods"
    scenarios = [("recorded owners", recorded, held, (19, 11, 8, 8, 8, 8)),
                 ("future U06 delegation", delegated, moved, (19, 11, 8, 7, 7, 7)),
                 ("interchangeable", {k: k for k in listed}, moved, (19, 11, 8, 7, 7, 7))]
    workers = (1, 2, 3, 4, 5, 19)
    print("Slots", workers)
    for label, deps in (("current", listed), ("previous", previous)):
        print(label, sum(map(len, deps.values())), "edges")

        @lru_cache(None)
        def ancestors(k):
            return deps[k].union(*(ancestors(d) for d in deps[k]))

        need(all(1 in ancestors(k) for k in deps if k != 1), "Check entry stage")
        need(ancestors(12) == deps.keys() - {12}, "Check release stage")
        for name, owners, stages, expected in scenarios:
            witness(deps, owners, stages)
            minimums = tuple(minimum(deps, owners, p) for p in workers)
            need(minimums == expected and minimums[3] == len(stages), name)
            print(name, minimums, "four-slot speedup", Fraction(len(deps), len(stages)))
    s = Fraction(2, len(listed))
    print("Four-slot Amdahl ceiling with only entry and release isolated", 1 / (s + (1-s)/4))


if __name__ == "__main__":
    check(Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parents[4] / "tasks.csv")
