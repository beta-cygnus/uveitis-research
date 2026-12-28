"""Compare two trusted, clean exports of the frozen 152-command workload."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
from statistics import median
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "schedule"))
try:
    from schedule import (BLOCKS, digest, inventory, overlap, pin, require,
                          trial, utc, versions)
finally:
    sys.path.pop(0)

FILES = ("model/exact.py", "proof/proof.py")
PAIRS = ("RC", "CR", "CR", "RC")
PLAN = [["warm", 0, 4, x] for x in "RC"]
PLAN += [["pair", i, 4, x] for i, row in enumerate(PAIRS, 1) for x in row]
PLAN += [["main", i, int(n), "C"] for i, row in enumerate(BLOCKS, 1) for n in row]


def sha(file):
    return hashlib.sha256(file.read_bytes()).hexdigest()


def sources():
    return {p.name: sha(p) for p in (HERE/"experiment.py", HERE/"PLAN.md",
                                     HERE.parent/"schedule"/"schedule.py")}


def trees(roots):
    info = {k: pin(r) for k, r in roots.items()}
    require(all(t["files"] == 522 for t in info.values()), "Expected two 522-file trees")
    items = {k: {p.relative_to(r).as_posix(): sha(p) for p in r.rglob("*") if p.is_file()}
             for k, r in roots.items()}
    a, b = items.values()
    require(a.keys() == b.keys() and {f for f in a if a[f] != b[f]} == set(FILES),
            "Expected changes in the two algorithm files only")
    for k in roots:
        info[k]["changed"] = {f: items[k][f] for f in FILES}
    return info


def check(data):
    require(data["digest"] == digest({k: v for k, v in data.items() if k != "digest"}), "Log digest")
    require(data["format"] == "paired-workload-1" and data["sources"] == sources(), "Runner or plan")
    require(data["design"] == PLAN and len(data["runs"]) == len(PLAN), "Incomplete design")
    require(data["start_utc"] < data["end_utc"], "Dates")
    require(data["commands_sha256"] == digest(data["commands"]), "Commands changed")
    require(data["count"] == len(data["commands"]) == len(data["tests"]) == 152 and
            sum(data["tests"]) == 234 and data["classes"] == [140, 8, 4], "Inventory")
    require(data["orders"]["A"] == list(range(152)), "Unexpected order")
    for spec, r in zip(PLAN, data["runs"], strict=True):
        require([r[k] for k in ("phase", "block", "n", "tree")] == spec and r["label"] == "A", "Run order")
        require([j[2] for j in r["jobs"]] == data["tests"], "Different command outcomes")
        require(type(r["elapsed"]) is int and all(type(x) is int for j in r["jobs"] for x in j), "Types")
        require(all(0 <= a < b <= r["elapsed"] and t >= 0 for a, b, t in r["jobs"]), "Intervals")
        require(overlap(r["jobs"]) <= r["n"], "Too many workers")


def report(data):
    check(data)
    runs = data["runs"]
    pair = {(r["block"], r["tree"]): r["elapsed"]/1e9 for r in runs if r["phase"] == "pair"}
    gains = []
    for i, row in enumerate(PAIRS, 1):
        a, b = pair[i, "R"], pair[i, "C"]
        gains.append((a-b)/a)
        print(i, row, f"{a:.5f} {b:.5f} {gains[-1]:+.3%}")
    wins = sum(g > 0 for g in gains)
    by_order = [median(g for g, o in zip(gains, PAIRS) if o == row) for row in ("RC", "CR")]
    adopt = median(gains) >= .05 and wins >= 3 and min(by_order) > 0
    print(f"Median paired reduction {median(gains):+.3%}, wins {wins}, "
          f"RC {by_order[0]:+.3%}, CR {by_order[1]:+.3%}. Adopt candidate {adopt}")
    main = [r for r in runs if r["phase"] == "main"]
    rows = {n: [r for r in main if r["n"] == n] for n in range(1, 5)}
    times = {n: [r["elapsed"]/1e9 for r in rr] for n, rr in rows.items()}
    t = {n: median(ts) for n, ts in times.items()}
    f = 2*t[2]/t[1]-1
    print(f"Effective serial fraction {f:.7f}", "nonphysical" if not 0 <= f <= 1 else "")
    for n, values in times.items():
        occ = median(sum(b-a for a, b, _ in r["jobs"])/(n*r["elapsed"]) for r in rows[n])
        speed = t[1]/t[n]
        print(n, "blocks", [round(v, 5) for v in values],
              f"median {t[n]:.5f}, speedup {speed:.5f}, efficiency {speed/n:.2%}, occupied {occ:.2%}")
        if n > 2:
            pred = t[1]*(f+(1-f)/n)
            print(f"Forecast {pred:.5f} {pred/t[n]-1:+.3%}, within 10% {abs(pred/t[n]-1)<=.1}")
    print("Lowest median", min(t, key=t.get), "workers.", len(PLAN)*152, "executed commands.")


def experiment(roots, dest):
    require(not dest.exists() and all(not (r/".git").exists() and not dest.is_relative_to(r)
                                       for r in roots.values()), "Clean exports and fresh external log required")
    trees_info = trees(roots)
    ref, info = inventory(roots["R"])
    cand, info_c = inventory(roots["C"])
    require(info == info_c and info["count"] == 152 and info["classes"] == [140, 8, 4], "Expected frozen queue")
    node = shutil.which("node")
    require(node, "Node not found")
    workers = {"R": ref, "C": cand}

    def runtime():
        return {k: versions(node, roots[k], workers[k], info) for k in roots}

    v = runtime()
    require(v["R"] == v["C"], "Runtimes differ")
    d = dict(**info, format="paired-workload-1", trees=trees_info, design=PLAN,
             sources=sources(), runtime=v["R"], start_utc=utc(), runs=[])
    with dest.open("x", encoding="utf8") as fp:
        json.dump(d, fp, separators=(",", ":"))

    def save():
        dest.write_text(json.dumps(d, separators=(",", ":"))+"\n", encoding="utf8", newline="\n")

    for phase, block, n, k in PLAN:
        r = trial(roots[k], workers[k], node, info, [phase, block, n, "A"])
        r["tree"] = k
        counts = [j[2] for j in r["jobs"]]
        require(d.setdefault("tests", counts) == counts and sum(counts) == 234, "Different test counts")
        d["runs"].append(r)
        save()
        print(phase, block, n, k, round(r["elapsed"]/1e9, 4), flush=True)
    d["end_utc"] = utc()
    require(trees(roots) == trees_info and runtime() == v and sources() == d["sources"], "Inputs changed")
    d["digest"] = digest(d)
    check(d)
    save()
    report(d)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("action", choices=("run", "check"))
    p.add_argument("log", type=Path)
    p.add_argument("--roots", nargs=2, type=Path, metavar=("ORIGINAL", "CANDIDATE"))
    a = p.parse_args()
    require(sys.dont_write_bytecode and sys.flags.no_site and not sys.flags.optimize, "Use -B -S without -O")
    roots = {k: r.resolve() for k, r in zip("RC", a.roots or [])}
    if a.action == "run":
        require(roots, "Supply both trusted trees")
        experiment(roots, a.log.resolve())
    else:
        data = json.loads(a.log.read_text(encoding="utf8"))
        if roots:
            require(trees(roots) == data["trees"], "Trees differ")
            for r in roots.values():
                require(all(data[k] == x for k, x in inventory(r)[1].items()), "Command list differs")
        report(data)


if __name__ == "__main__":
    main()
