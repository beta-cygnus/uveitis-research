"""Certify the complete N + K task graph with unit task durations."""
from collections import Counter
import csv
from functools import cache
from itertools import combinations
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[3]
N = {f"N{i:02}" for i in range(1,21)}
K = {f"K{i:02}" for i in range(1,10)}
PARENTS = {"K01":"N14","K02":"K01","K03":"K01","K04":"K01","K05":"K01",
           "K06":"K02 K03 K05","K07":"K04 K06","K08":"K03","K09":"K07 K08"}


def graph():
    with (ROOT/"tasks.csv").open(encoding="utf8",newline="") as f:
        data = list(csv.DictReader(f))
    rows = {r["id"]:r for r in data}
    assert len(rows)==len(data)
    assert {k for k in rows if k[0] in "NK"}==N|K
    assert {k for k,r in rows.items() if r["status"]=="external"}=={"Q1","Q2","Q3"}
    assert all(rows[k]["status"]=="done" for k in N|{"W7"})
    parents = {}
    for k in sorted(N|K):
        r = rows[k]
        deps = r["requires"].split()
        assert deps and len(deps)==len(set(deps))
        if k in K:
            assert deps==PARENTS[k].split()
        else:
            assert deps==["W7"] if k=="N01" else set(deps)<=N
        parents[k] = set(deps)-{"W7"}
        assert r["status"] in ("done","active","planned")
        if r["status"]!="planned":
            assert all(rows[j]["status"]=="done" for j in deps)
        if r["status"]=="done":
            p = (ROOT/r["artifact"]).resolve()
            assert p.is_relative_to(ROOT) and p.is_file()
    assert sum(map(len,parents.values()))==46
    # Both stages have one terminal task. No overlap can skip the N14 -> K01 link.
    assert all(any(j in parents[k] for k in N) for j in N-{"N14"})
    assert all(any(j in parents[k] for k in K) for j in K-{"K09"})
    doc = (ROOT/"TASKS.md").read_text(encoding="utf8")
    diagrams = [part for part in doc.split(chr(96)*3) if part.startswith("mermaid") and "K01[" in part]
    assert len(diagrams)==1
    diagram, = diagrams
    edges = re.findall(r"(\w+)\s*-->\s*(\w+)",diagram)
    assert len(edges)==13 and set(edges)=={(j,k) for k in K for j in parents[k]}
    for k in K|{"N14"}:
        assert re.search(rf'^\s*{k}\[.+?\]:::{rows[k]["status"]}$',diagram,re.M)
    count = Counter(rows[k]["status"] for k in K)
    assert (f"{count['done']} of 9 complete · {count['active']} active · "
            f"{count['planned']} planned") in doc
    for k in K:
        r = rows[k]
        line, = [s for s in doc.splitlines() if s.startswith("| "+k+" |")]
        assert all(r[field] in line for field in ("status","title","exit_condition","requires"))
        if r["status"]=="done":
            assert "]("+r["artifact"]+")" in line
    return rows,parents


def optimal(parents,keys,workers):
    names = sorted(keys)
    bit = {k:1<<i for i,k in enumerate(names)}
    need = {k:sum(bit[j] for j in parents[k]&keys) for k in names}
    complete = (1<<len(names))-1

    @cache
    def visit(done):
        if done==complete:
            return 0,()
        ready = [k for k in names if not done&bit[k] and not need[k]&~done]
        assert ready, "cycle"
        # An idle worker can always bring a ready unit task forward.
        best = len(names)+1
        witness = ()
        for group in combinations(ready,min(len(ready),workers)):
            length,tail = visit(done|sum(bit[k] for k in group))
            if length+1<best:
                best,witness = length+1,(group,)+tail
        return best,witness

    length,waves = visit(0)
    check = set()
    for wave in waves:
        assert 0<len(wave)<=workers and not (check&set(wave))
        assert all((parents[k]&keys)<=check for k in wave)
        check.update(wave)
    assert check==keys and len(waves)==length
    return length,waves


def main():
    _,deps = graph()
    for p,(n,k) in enumerate(zip((20,11,9,7,7,7,6),(9,6,5,5,5,5,5),strict=True),1):
        assert optimal(deps,N,p)[0]==n
        assert optimal(deps,K,p)[0]==k
        both,waves = optimal(deps,N|K,p)
        assert both==n+k
        print(f"{p} workers, {n}+{k}={both} stages, {29/both:.3f}x")
        if p in (3,4):
            print(" | ".join(" ".join(w) for w in waves))
    print("PASS 29 tasks, 46 internal dependencies, completed W7, three open external questions")


if __name__=="__main__":
    main()
