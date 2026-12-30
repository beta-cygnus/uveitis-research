"""Small independent endpoint oracle for one signed-peak comparison."""
import argparse
from collections import Counter
from decimal import Decimal
from fractions import Fraction as F
from itertools import product
import json
from pathlib import Path

MODES = ("common", "group", "animal", "eye")
HERE = Path(__file__).resolve().parent


def require(ok, label):
    if not ok:
        raise ValueError(label)


def solve(rows, G, mode):
    """Use only small, valid synthetic profile tables. Runtime grows as 2**blocks."""
    G = F(G)
    require(G >= 1 and mode in MODES and 2 <= len(rows) <= 10, "Small-table domain")
    seen = set()
    data = []
    counts = Counter((r[0], r[1]) for r in rows)
    sizes = Counter(g for g, _ in counts)
    require(set(sizes) == {"R", "V"}, "Groups")
    require(len({i.casefold() for g,i in counts}) == len(counts), "Animal identifiers")
    blocks = {}
    for g, animal, side, *waves in rows:
        eye = (g, animal, side)
        a, b, c, d = map(F, waves)
        require(side in ("L","R") and eye not in seen and min(a,b,c,d) > 0, "Eye")
        seen.add(eye)
        key = eye[:MODES.index(mode)]
        idx = blocks.setdefault(key, len(blocks))
        w = F(1 if g == "V" else -1, sizes[g] * counts[g,animal])
        data.append((w, b-a, d-c, idx))
    require(sum(v[0] for v in data) == 0 and sum(abs(v[0]) for v in data) == 2, "Weights")

    def evaluate(h):
        num = sum(w*(h[k]*p1-p0) for w,p0,p1,k in data)
        den = sum(abs(w)*(1+h[k]) for w,p0,p1,k in data)
        return num, den, h

    corners = [evaluate(h) for h in product(sorted({1/G,G}), repeat=len(blocks))]
    low, high = min(corners), max(corners)
    if low[0] < 0 < high[0]:
        t = -low[0]/(high[0]-low[0])
        chosen = tuple((1-t)*x + t*y for x,y in zip(low[2], high[2]))
        num, den, h = evaluate(chosen)
        require(num == 0, "Interior root")
    else:
        num, den, h = min(corners, key=lambda c: abs(c[0])/c[1])
    E = abs(num)/den
    require(all(1/G <= x <= G for x in h), "Gain range")
    if E:
        require(all((n if num>0 else -n) >= E*d for n,d,_ in corners), "Global lower bound")
    residual = F(0)
    for w,p0,p1,k in data:
        e1 = (1 if w > 0 else -1)*num/den
        e0 = -e1
        require(abs(e1) == abs(e0) == E, "Two separate date errors")
        residual += w*(h[k]*(p1-e1)-(p0-e0))
    require(residual == 0, "Corrected signed peak contrast")
    return E


def examples():
    cases = []

    def add(name, G, rows, expected=None):
        rows = [list(map(str,r)) for r in rows]
        vals = [solve(rows,G,m) for m in MODES]
        require(vals == sorted(vals,reverse=True), "Nested gains")
        if expected is not None:
            require(vals == list(map(F,expected)), name)
        cases.append(dict(name=name, G=str(G), rows=rows, expected=dict(zip(MODES,map(str,vals)))))
        return vals

    def make(*items):
        # Alternate a levels without changing the requested P values.
        def b(a,p):
            return format(Decimal(a)+Decimal(p), 'f')
        return [[g,i,s,100,b(100,p0),120,b(120,p1)] for g,i,s,p0,p1 in items]

    def pair(p0,p1,r0=0,r1=0):
        return make(("R","A","L",r0,r1), ("V","B","R",p0,p1))

    add("fixed-three", 1, pair(0,12), [3]*4)
    add("fixed-four", 1, pair(0,16), [4]*4)
    add("all-zero-peaks", "1.1", pair(0,0), [0]*4)
    add("signed-changes", 1, pair(-11,-5,-2,-16), [5]*4)
    add("low-endpoint-zero", 2, pair(5,10), [0]*4)
    add("high-endpoint-zero", 2, pair(20,10), [0]*4)
    add("interior-zero", 2, pair(13,10), [0]*4)
    add("constant-common-ratio", 2, pair(6,-6), [3,2,2,2])
    add("numerator-alone-fails", 2, pair(13,-1), ["5/2"]*4)
    add("zero-final-peaks", 2, pair(9,0,-3,0), [2]*4)
    add("zero-starting-peaks", "1.10", pair(0,12), ["20/7"]+["400/147"]*3)
    add("gain-per-arm-needed", "1.1", pair(23,20,20,20), ["5/7",0,0,0])
    extra = ("V","C","R",5,0)
    add("gain-per-animal-needed", 2, make(("R","A","L",0,12),("R","B","R",0,-12),extra),
        ["5/6","5/6",0,0])
    add("gain-per-eye-needed", 2, make(("R","A","L",0,12),("R","A","R",0,-12),extra),
        ["5/6","5/6","5/6",0])
    add("animal-weighting", 1, make(("R","A","L",0,12),("R","A","R",0,-2),
        ("R","B","L",0,13),("V","C","R",0,9)), [0]*4)
    base = make(("R","A","L",0,31),("R","A","R",0,-5),("R","B","L",0,-2),
                ("V","C","R",18,29),("V","C","L",18,-2),("V","D","R",18,7),
                ("V","E","L",18,-6))
    ref = add("four-distinct-levels", "1.25", base)
    require(len(set(ref)) == 4 and min(ref)>0, "Distinct positive thresholds")
    add("swap-arms", "1.25", [["R" if r[0]=="V" else "V",*r[1:]] for r in base], ref)
    add("reverse-both-waves", "1.25", [[g,i,s,b,a,d,c] for g,i,s,a,b,c,d in base], ref)
    add("reverse-rows", "1.25", base[::-1], ref)
    add("scale-five", "1.25", [[g,i,s,*(5*int(x) for x in v)] for g,i,s,*v in base],
        [5*x for x in ref])
    add("sub-display-positive", 1, pair(0,"0.00000000000000000001"), [F(1,4*10**20)]*4)
    add("gain-near-unity", "1.00000000000000000001", pair(10,9,4,-2))
    add("just-beyond-upper", 2, pair("20.000000000000000001",10))
    add("just-beyond-lower", 2, pair("4.999999999999999999",10))
    add("small-wave-large-error", 1, [["R","A","L",1,1,1,"0.01"],["V","B","R",1,50,1,1]])
    add("equal-peak-unequal-trough", 1, [["R","A","L",10,15,60,69],
        ["V","B","R",10,15,10,19]], [0]*4)
    for j,G in enumerate(("1","1.01","1.05","1.1","1.15","1.25","1.5","2")):
        layout = [("R","x1","L"),("V","y2","L"),("R","x3","R"),("V","y2","R"),
                  ("V","y4","L"),("V","y5","R"),("R","x1","R")]
        waves = [(g,i,s,(17*k+19*j)%43-21,(7*k*k-13*j)%51-25)
                 for k,(g,i,s) in enumerate(layout)]
        add("mixed-"+str(j+1), G, make(*waves))
    require(len(cases) == len({c["name"] for c in cases}) == 34, "Fixture count")
    return cases


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write",action="store_true",help="Replace cases.json with generated examples.")
    args = parser.parse_args()
    cases = examples()
    target = HERE/"cases.json"
    if args.write:
        target.write_text("[\n"+",\n".join(json.dumps(c,separators=(",",":")) for c in cases)
                          +"\n]\n",encoding="ascii")
    require(json.loads(target.read_text(encoding="ascii")) == cases, "Fixture file")
    print("PASS 34 synthetic tables, 136 exact peak thresholds and corrected contrasts")
