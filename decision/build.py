"""Assemble a single offline file from checked results. Run without --write to verify."""
from argparse import ArgumentParser
from base64 import b64encode
import csv
from hashlib import sha256
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT/"bridge"/"adaptive"))
import certificate
import stress


def check(ok, note):
    if not ok:
        raise ValueError(note)


def fieldset():
    entries = certificate.read(ROOT/"components"/"projection.csv")
    plans = []
    for label, cap, terminal, rule, expected in (stress.CASES[i] for i in (0, 3, 2)):
        visits = {}
        potential = {}
        for m, seq in entries.items():
            pairs, active, n, _, _ = stress.analyze(m, seq, cap, terminal, rule)
            defer = (stress.FREE_DEFER if rule == "free" else certificate.DEFER)[m]
            check(n == len(active-defer), "review cost mismatch")
            visits[m] = [2 if w in defer else 1 if w in active else 0 for w in range(1,13)]
            potential[m] = sorted(a for a,b in pairs)
        check(sum(map(len,potential.values())) == expected[0], label)
        plans.append(dict(visits=visits,windows=potential,counts=list(expected)))
    sums = {m:list(seq.values()) for m,seq in entries.items()}
    with (ROOT/"bridge"/"cost.csv").open(encoding="utf8") as f:
        docs = list(csv.DictReader(f))
    budgets = {}
    for row in docs:
        b = int(row["budget"])
        if b > 58:
            continue
        masks = [sum(1 << (int(w)-1) for w in row[m].split("|") if w) for m in entries]
        meta = [int(row[k]) for k in ("used","missed_eyes_max","covered_windows","represented",
                                      "bilateral_events","anchor")]
        check(meta[0] == sum(x.bit_count() for x in masks) <= b, "schedule budget")
        budgets.setdefault(row["policy"], {})[b] = meta + masks
    check(len(budgets) == 4, "missing rules")
    sample = {}
    for name in ("roster","scores","views","erg"):
        sample[name] = (ROOT/"window"/"fictional"/(name+".csv")).read_text(encoding="ascii")
        check(all(row.startswith("DEMO,") for row in sample[name].splitlines()[1:]), "Only synthetic rows")
    return dict(plans=plans, budgets=budgets, sums=sums, sample=sample)


def build():
    page = (HERE/"page.html").read_text(encoding="utf8")
    css = (HERE/"style.css").read_text(encoding="utf8")
    app = (HERE/"app.js").read_text(encoding="utf8")
    math = (HERE/"math.js").read_text(encoding="utf8")
    data = json.dumps(fieldset(), separators=(",",":")).replace("<","\\u003c")
    report = (ROOT/"window"/"report.js").read_text(encoding="utf8")
    ui = (HERE/"cohort.js").read_text(encoding="utf8")
    js = math+"\n"+report+"\nconst project = "+data+";\n"+app+"\n"+ui
    check("</script" not in js.lower() and "</style" not in css.lower(), "Unsafe inline content")
    for key, body in (("CSS",css),("JS",js)):
        hashcode = b64encode(sha256(body.encode()).digest()).decode()
        page = page.replace("%%HASH_"+key+"%%",hashcode).replace("%%"+key+"%%",body)
    check("%%" not in page, "Unplaced template token")
    check(len(page.encode()) < 160000, "Unexpected size")
    return page


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    path = ROOT/"Validation.html"
    output = build()
    if args.write:
        path.write_text(output, encoding="utf8", newline="\n")
    check(path.read_text(encoding="utf8")==output, "Offline file has changed")
    print("Verified", len(output.encode()), "bytes in the offline decision file")
