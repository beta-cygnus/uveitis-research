"""Run the additional release checks offline without changing the benchmark queue."""
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
import argparse
import csv
from pathlib import Path
import subprocess
import sys
from xml.etree import ElementTree as ET


ROOT = Path(__file__).resolve().parents[1]
COMMANDS = (
    "parallel/owners/owners.py", "parallel/owners/test_owners.py",
    "parallel/combined.py", "parallel/overhead.py",
    "parallel/release/check.py", "parallel/release/test_check.py",
    "parallel/kit_check.py", "validation/reference/bounds.py",
)


def require(value, why):
    if not value:
        raise ValueError(why)


def graph():
    with (ROOT/"tasks.csv").open(encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    board = {r["id"]: r for r in rows}
    require(len(rows) == len(board), "Repeated task")
    root = ET.parse(ROOT/"Current.svg").getroot()
    groups = root.findall(".//{http://www.w3.org/2000/svg}g")
    status = [(g.get("id"), g.get("data-status")) for g in groups if "data-status" in g.attrib]
    arrows = [(g.get("data-from"), g.get("data-to")) for g in groups if "data-to" in g.attrib]
    scope = {k for k in board if k.startswith(("Z", "Q"))} | {"Y11"}
    require(Counter(status) == Counter((k, board[k]["status"]) for k in scope), "Graph node discrepancy")
    edges = [(a,k) for k in board if k.startswith("Z") for a in board[k]["requires"].split()]
    require(Counter(arrows) == Counter(edges), "Graph dependency discrepancy")
    stats = Counter(board[k]["status"] for k in board if k.startswith(("Y","Z")))
    require(sum(stats.values()) == 65, "Recalculate the graph for a different scope")
    summary = " ".join("".join(root.itertext()).split())
    for metric in (f"{stats['done']} of 65 complete", f"{stats['active']} active",
                   f"{stats['planned']} planned", "3 external questions open"):
        require(metric in summary, "Graph text discrepancy: " + metric)
    for k in scope:
        row = board[k]
        if row["status"] == "done":
            require(all(board[key]["status"] == "done" for key in row["requires"].split()),
                    "Unfinished prerequisite for " + k)
        if k.startswith("Q"):
            require(row["status"] == "external", "Reassess external evidence status")
        if row["status"] in ("done","external"):
            require((ROOT / row["artifact"]).is_file(), "Missing artifact for " + k)
    print("PASS current graph and register with", len(edges), "release dependencies")


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--kit", type=Path, help="also check the separate extracted compact package")
    cli.add_argument("--jobs", type=int, default=4, choices=range(1,5))
    args = cli.parse_args()
    graph()
    work = [(name,) for name in COMMANDS]
    if args.kit:
        work.append(("parallel/kit_check.py", str(args.kit.resolve())))

    def run(job):
        result = subprocess.run([sys.executable, "-B", "-S", *job], cwd=ROOT,
                                stdin=subprocess.DEVNULL, capture_output=True)
        if result.returncode:
            sys.stdout.buffer.write(result.stdout)
            sys.stderr.buffer.write(result.stderr)
            raise SystemExit("FAILED " + job[0])
        return "PASS " + job[0] + (" (separate kit)" if len(job) > 1 else "")

    with ThreadPoolExecutor(max_workers=args.jobs) as pool:
        for label in pool.map(run, work):
            print(label)
    print(f"Graph and {len(work)} supplemental commands passed.")


if __name__ == "__main__":
    main()
