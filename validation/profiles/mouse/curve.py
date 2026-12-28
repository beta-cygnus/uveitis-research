"""Build exact aggregate counts for the offline control demonstration.

Keys are split and string error percent. Rows index imposed reduction 0..99%.
Each row contains four eye counts (either, nominal, matched, direct), then
mouse counts with any hit (either, nominal), both eyes hit (either, nominal),
and eyes excluded at 25% that fit only in reverse at the displayed reduction.
"""
import csv
from fractions import Fraction as Q
from hashlib import sha256
from pathlib import Path

from frontier import frontier
import source


HERE = Path(source.__file__).resolve().parent
PANELS = dict(DMDnull=12, Mdx=16, Mdx2cv=16, Mdx52=6, Mdx5cv=16)
MATCHED_25 = {"lower": (105,99,45,1), "upper": (27,9,0,0)}
ERRORS = (0,5,10,20)


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def row(animals, t):
    either = nominal = matched = direct = back = 0
    either_m = nominal_m = either_both = nominal_both = 0
    for pair in animals:
        n = m = 0
        for f, cutoff, fixed, hit25 in pair:
            rejected = t < f.F
            reverse = f.L <= t <= f.U
            n += rejected and not reverse
            m += rejected
            matched += t < cutoff
            direct += t <= fixed
            back += hit25 and rejected and reverse
        either += n
        nominal += m
        either_m += n > 0
        nominal_m += m > 0
        either_both += n == 2
        nominal_both += m == 2
    require(either == either_m + either_both and nominal == nominal_m + nominal_both,
            "Eye counts do not reconcile with animal counts")
    require(either + back <= nominal and matched <= nominal, "Inconsistent nested rules")
    return [either,nominal,matched,direct,either_m,nominal_m,either_both,nominal_both,back]


def block(mice, offset, pct):
    e = Q(pct,100)
    k = (1-e)/(1+e)
    animals = []
    for mouse in mice:
        pair = []
        for eye in mouse:
            a,b,c,d = eye[offset:offset+4]
            f = frontier(a,b,c,d,e)
            if f is None:
                continue
            if offset == 0:
                require(f.F == k*c/d, "Lower nominal and matched cutoffs differ")
            pair.append((f, k*c/d, Q(4,5)*c/d, not any(f.fits(Q(3,4)))))
        if pair:
            animals.append(pair)
    return dict(eyes=sum(map(len,animals)), mice=len(animals),
                both=sum(len(pair)==2 for pair in animals),
                rows=[row(animals,Q(100-p,100)) for p in range(100)])


def verify(data):
    with (HERE/"detection.csv").open(encoding="ascii", newline="") as f:
        baseline = [r for r in csv.DictReader(f) if r["panel"] == "current"]
    seen = set()
    for r in baseline:
        s,p = r["split"],r["error_percent"]
        require((s,p) not in seen, "Duplicate comparison")
        seen.add((s,p))
        d = data[s][p]
        get = lambda name: int(r[name])
        require(d["eyes"] == get("eligible_eyes") and d["both"] == get("mice_both_eligible")
                and d["mice"] == d["both"] + get("mice_one_eligible"), "Eligibility changed")
        expected = [get("either_eyes"), get("nominal_eyes"),
                    MATCHED_25[s][ERRORS.index(int(p))], get("peak_eyes")]
        expected.extend(get(a+"_mice_1")+get(a+"_mice_2")+get(a+"_single_eye_hits")
                        for a in ("either","nominal"))
        expected.extend(get(a+"_mice_2") for a in ("either","nominal"))
        require(d["rows"][25] == expected + [0], "Mismatch at 25% reduction")
        require(d["rows"][0] == [0]*9, "Unexpected unmodified control hit")
    require(len(seen) == 8, "Missing comparison")
    for s,counts in (("lower",(23,119,17,60,6,59,37)), ("upper",(116,119,59,60,57,59,0))):
        r = data[s]["10"]["rows"][75]
        require(tuple(r[:2]+r[4:]) == counts, "Mismatch at 75% reduction")


def curves():
    text = (HERE/"profiles.csv").read_text(encoding="ascii")
    require(sha256(text.encode("ascii")).hexdigest() == source.LOCK, "Profile data changed")
    panels = source.parse(text, PANELS)
    mice = [m for name, group in panels.items() if name != "Mdx52" for m in group]
    require(len(mice) == 60, "Expected four current panels")
    data = {name: {str(e): block(mice,i,e) for e in ERRORS}
            for i,name in enumerate(("lower","upper"))}
    verify(data)
    return data


if __name__ == "__main__":
    import json
    result = curves()
    require(json.loads(json.dumps(result)) == result, "JSON round trip failed")
    print("PASS 800 reduction settings, 8 comparison rows, both 75% reversal checks")
