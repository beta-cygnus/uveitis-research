"""Compare complete browser aggregates and rejection decisions with the archived Python tool."""
import argparse
import importlib.util
import json
from pathlib import Path
import random
import subprocess

HERE = Path(__file__).resolve().parent
TOKEN = "SYNTH_PrivateSentinel"
A = TOKEN + ",R,0,4,0,clear,none,100,good"
B = TOKEN + ",R,7,3,1,clear,none,80,good"


def fixtures(archive, example):
    def csv(*rows):
        return "\n".join([archive.HEADER,*rows])+"\n"
    pair = csv(A,B)
    standard = ["0,7",1,1,20]
    yield True, [example,"0,7,14",1,1,20]
    yield True, [pair,*standard]
    yield True, [pair.rstrip("\n"),"0,7","1","1","20"]
    yield True, [pair.replace("\n","\r\n"),*standard]
    yield True, [pair.replace("\n","\r\n",1),*standard]
    ids = ["constructor","toString","valueOf","hasOwnProperty","0","A","a","x"*32]
    yield True, [csv(*(s.replace(TOKEN,k) for s in (B,A) for k in ids)),*standard]
    for x,y,p in [("00000000","1",1),("99999999.999995","79999999.999996",20),
                  ("99999999.999995","79999999.999997",20),("99999999.999999","0",100),
                  ("99999999.999999","0.000001",100),("0.000005","0.000004",20),
                  ("0.000005","0.000003",40),("0.000001","0",100)]:
        yield True, [csv(A.replace(",100,",","+x+","),B.replace(",80,",","+y+",")),
                     "0,7","1",1,p]

    rng = random.Random(4927)
    for trial in range(60):
        times = sorted(rng.sample(range(999999),rng.randint(2,10)))
        rows = []
        for j in range(rng.randint(1,14)):
            for eye in rng.choice([("L",),("R",),("L","R")]):
                for t in times:
                    v,s = rng.choice("01234_").strip("_"),str(rng.randrange(5))
                    view = rng.choice(["clear"]*6 + ["partial"]*3 + ["ungradable","missing"])
                    reason = rng.choice(["technical","detachment","unknown","whiteout"])
                    if view=="clear":
                        reason = "none"
                    if view=="ungradable":
                        s = ""
                    if view=="missing":
                        v,s,reason = "","","absent"
                    quality = rng.choice(["good"]*5+["poor","missing"])
                    amp = rng.choice(["0","10","7.000001",str(rng.randint(1,99999999))])
                    if quality=="missing":
                        amp = ""
                    rows.append(",".join([f"SYNTH_{j}",eye,str(t),v,s,view,reason,amp,quality]))
        rng.shuffle(rows)
        yield True, [csv(*rows),",".join(map(str,times)),trial%4+1,str(rng.randint(1,4)),
                     rng.randint(1,100)]

    for text in ("",archive.HEADER+"\n",pair+"\n",pair+"\r",pair.replace("\n","\r"),
                 pair.replace("\n","\r\r\n"),"\ufeff"+pair,pair.replace("clear","clear\0"),
                 pair.replace("good","go\u2028od"),pair.replace(TOKEN,"café"),pair.lower(),
                 pair.replace("clear",'"clear"'),pair.replace("clear","clear "),
                 pair.replace(TOKEN,"x"*130),csv(A),csv(A,A,B),csv(B.replace(",R,",",L,"),A)):
        yield False,[text,*standard]
    bad = [
        ["", "@bad", "=bad", "+x", "-x", "_x", "__proto__", "y"*33, "x.y","x\t"],
        ["r","LR","M",""], ["0.0","07","+0","-1","1e3","1000000","1"],
        ["04","5","-1","1.0"], ["","5","01","-1"],
        ["Clear","partial","ungradable","missing","none"],
        ["absent","None","unknown","other","technical","whiteout"],
        ["","1e2","0.","-0",".1","1.0000000","NaN","Infinity","1_0","+1","100000000"],
        ["missing","OK","","Good"]]
    for i,pool in enumerate(bad):
        for t in pool:
            fields = A.split(",")
            fields[i] = t
            yield False,[csv(",".join(fields),B),*standard]
    for token in ("4,0,partial,none","4,,partial,technical","4,0,ungradable,whiteout",
                  "4,,ungradable,none",",,ungradable,absent","4,,missing,absent",
                  ",,missing,unknown",",,clear,none"):
        yield False,[csv(A.replace("4,0,clear,none",token),B),*standard]
    for t in ("",",","0","0,7,","0,0","0,7,1","0,1,7","7,0","0, 7","0,07","0,7\n",
              "0,7\r\n","0,7\0","0,1000000","0,+7","０,7","0,7.0",
              ",".join(map(str,range(129))),"7"*500000):
        yield False,[pair,t,1,1,20]
    for i,hi in enumerate([4,4,100]):
        for bad in (None,True,False,"","NaN","1e0","1\n","1.0","01"," 1","+1",0,-1,hi+1,1.1):
            args = standard.copy()
            args[i+1] = bad
            yield False,[pair,*args]
    # Maximum valid schedule length and row count, and inputs beyond each bound.
    times = tuple(map(str,range(999872,1000000)))
    yield True,[csv(*(A.replace(",0,4,",","+t+",4,") for t in times)),
                ",".join(times),4,4,"100"]
    long = csv(*(row.replace(TOKEN,f"SYNTH_{n:026d}") for n in range(25000) for row in (A,B)))
    yield True,[long,*standard]
    yield False,[long+A+"\n",*standard]
    yield False,["x"*5000001,*standard]
    yield False,["\n"*120000,*standard]


def python_result(module, args):
    text,schedule,*raw = args
    try:
        values = [module.integer(x,1,hi) if type(x) is str else x
                  for x,hi in zip(raw,(4,4,100))]
        return module.audit(text.encode("utf-8"),schedule,*values)
    except module.Invalid:
        return None


def run(args):
    spec = importlib.util.spec_from_file_location("archive_check", args.archive/"archive.py")
    archive = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(archive)
    example = (args.archive/"synthetic.csv").read_bytes().decode("ascii")
    if args.page:
        if args.library.read_text(encoding="utf-8").strip() not in args.page.read_text(encoding="utf-8"):
            raise AssertionError("Inline page does not contain the same library source.")
    n = yes = 0
    cmd = [args.node, str(HERE/"runner.cjs"), str(args.library)]
    with subprocess.Popen(cmd,stdin=subprocess.PIPE,stdout=subprocess.PIPE) as node:
        try:
            for n,(valid,params) in enumerate(fixtures(archive,example),1):
                expected = python_result(archive,params)
                if valid != (expected is not None):
                    raise AssertionError(f"Fixture {n} inconsistent with Python")
                node.stdin.write((json.dumps(params,ensure_ascii=True)+"\n").encode("ascii"))
                node.stdin.flush()
                response = json.loads(node.stdout.readline())
                if response["ok"] != valid or TOKEN in json.dumps(response):
                    raise AssertionError(f"Acceptance or privacy mismatch in fixture {n}")
                if valid:
                    yes += 1
                    if json.dumps(response["result"])!=json.dumps(expected):
                        raise AssertionError(f"Aggregate mismatch in fixture {n}")
        finally:
            node.stdin.close()
        if node.wait(timeout=10) != 0:
            raise RuntimeError("Browser library test helper failed.")
    print(f"PASS {yes} complete aggregates and {n-yes} invalid inputs, including size limits.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive",type=Path,default=HERE.parent/"archive")
    parser.add_argument("--node",default="node")
    parser.add_argument("--library",type=Path,default=HERE/"same-eye.js")
    parser.add_argument("--page",type=Path,help="optional local HTML to check for inline source equality")
    run(parser.parse_args())
