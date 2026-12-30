"""Recommended replay of the 144 two-wave rows with an early peak check."""
from batch import SOURCE,trial,hashes,report,HERE,need
import argparse, json, platform, subprocess
from statistics import median

NAMES=SOURCE+("quick.cjs","fast.py")


def recompute():
    trials=[]
    trial(4,"quick.cjs")
    for p in (1,2,3,4, 2,3,4,1, 3,4,1,2):
        r=trial(p,"quick.cjs")
        print("revised",p,round(r["ns"]/1e9,4),flush=True)
        trials.append(dict(kernel="quick.cjs",**r))
    return dict(files=hashes(NAMES),python=platform.python_version(),
                node=subprocess.check_output(["node","--version"],encoding="utf8").strip(),runs=trials)


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--workers",type=int,choices=(1,2,3,4),default=4)
    mode=parser.add_mutually_exclusive_group()
    mode.add_argument("--measure",action="store_true")
    mode.add_argument("--report",action="store_true")
    args=parser.parse_args()
    if args.measure or args.report:
        d=recompute() if args.measure else json.loads((HERE/"fast.json").read_text(encoding="utf8"))
        need(hashes(NAMES)==d["files"] and all(r["kernel"]=="quick.cjs" for r in d["runs"]),"Inputs")
        report(dict(d,files={k:d["files"][k] for k in SOURCE}),False)
        if args.measure:print(json.dumps(d))
    else:
        rec=trial(args.workers,"quick.cjs")
        print("PASS all 144 rows",rec["sha"],"elapsed",round(rec["ns"]/1e9,3),"seconds")


if __name__=="__main__":
    main()
