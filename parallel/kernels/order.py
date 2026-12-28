"""One fixed, four-worker comparison. Never time anything in check mode."""
from pathlib import Path
from statistics import median
import argparse
import json
import shutil
import sys
from experiment import (HERE, check, digest, inventory, overlap, pin, require, sha,
                        trial, utc, versions)

PAIRS = ("AB", "BA", "BA", "AB")
PLAN = [["warm", 0, 4, x] for x in "BA"] + [
    ["pair", i, 4, x] for i,p in enumerate(PAIRS,1) for x in p]


def pins():
    return {name:sha(HERE/name) for name in ("Order.md","order.py","metrics.json")}


def verify(log, base):
    require(log["digest"]==digest({k:v for k,v in log.items() if k!="digest"}),"Log digest")
    require(log["pins"]==pins() and log["start"]<log["end"],"Protocol or dates")
    require(log["runtime"]==base["runtime"] and log["tree"]==base["trees"]["C"],"Runtime or tree")
    require(log["commands"]==base["commands_sha256"] and log["orders"]==base["orders"],"Inventory")
    results = {}
    for spec, row in zip(PLAN,log["runs"],strict=True):
        require([row[k] for k in ("phase","block","n","label")]==spec, "Order")
        j = row["jobs"]
        require([t for _,_,t in j]==base["tests"],"Results")
        require(type(row["elapsed"]) is int and all(type(x) is int for t in j for x in t),"Times")
        require(all(0<=a<b<=row["elapsed"] for a,b,_ in j) and overlap(j)<=4,"Intervals")
        if row["label"]=="B":
            require(overlap(j[-4:])==1,"Browser overlap")
        if row["phase"]=="pair":
            results[row["block"],row["label"]]=row["elapsed"]/1e9
    gains = []
    for i,p in enumerate(PAIRS,1):
        a,b = results[i,"A"],results[i,"B"]
        gains.append(1-b/a)
        print(i,p,f"A {a:.5f}s B {b:.5f}s change {gains[-1]:+.4%}")
    by_order = [median(g for p,g in zip(PAIRS,gains) if p==o) for o in ("AB","BA")]
    wins = sum(g>0 for g in gains)
    adopt = median(gains)>=.05 and wins>=3 and min(by_order)>0
    print(f"Median saving {median(gains):+.4%}, wins {wins}, AB {by_order[0]:+.4%}, "
          f"BA {by_order[1]:+.4%}. Adopt B {adopt}.")


def measure(root,path,base):
    tree = base["trees"]["C"]
    expected = {k:tree[k] for k in ("files","fingerprint")}
    require(not path.exists() and not path.is_relative_to(root) and not (root/".git").exists(),"Paths")
    require(pin(root)==expected,"Snapshot")
    v,info = inventory(root)
    require(all(base[k]==x for k,x in info.items()),"Inventory")
    node = shutil.which("node")
    require(node and versions(node,root,v,info)==base["runtime"],"Runtime")
    log = dict(pins=pins(),tree=tree,runtime=base["runtime"],commands=base["commands_sha256"],
               orders=info["orders"],start=utc(),runs=[])
    def save():
        path.write_text(json.dumps(log,separators=(",",":"))+"\n",encoding="utf8",newline="\n")
    path.touch(exist_ok=False)
    save()
    for spec in PLAN:
        r = trial(root,v,node,info,spec)
        require([t for _,_,t in r["jobs"]]==base["tests"],"Different test results")
        log["runs"].append(r)
        save()
        print(*spec,r["elapsed"]/1e9,flush=True)
    log["end"]=utc()
    require(pin(root)==expected and versions(node,root,v,info)==base["runtime"],"Tree or runtime changed")
    log["digest"]=digest(log)
    verify(log,base)
    save()


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("log",type=Path)
    p.add_argument("--time-candidate",type=Path)
    args=p.parse_args()
    base=json.loads((HERE/"metrics.json").read_text(encoding="utf8"))
    check(base)
    if args.time_candidate:
        require(sys.dont_write_bytecode and sys.flags.no_site and not sys.flags.optimize,"Use -B -S")
        measure(args.time_candidate.resolve(),args.log.resolve(),base)
    else:
        verify(json.loads(args.log.read_text(encoding="utf8")),base)
