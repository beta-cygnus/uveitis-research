"""Exact four-cell electrical interaction check, using rational arithmetic only."""
from collections import Counter, defaultdict
from fractions import Fraction as F
import json
from pathlib import Path
import sys


CELLS = ("A0", "A1", "B0", "B1")
MODES = ("common", "background", "cohort", "cell", "animal", "eye")


def require(ok, detail):
    if not ok:
        raise ValueError(detail)


def solve(rows, G, U, mode):
    """Return a Boolean. Every accepted table is checked via explicit eye corrections."""
    G, U = F(G), F(U)
    require(mode in MODES and G >= 1 and U >= 0, "Limits or mode")
    L, H = 1/G, G
    counts = Counter((c,m) for c,m,*_ in rows)
    numbers = Counter(c for c,m in counts)
    require(set(numbers)==set(CELLS), "Four cells required")
    seen, owners = set(), {}
    blocks = defaultdict(lambda: [F(0),F(0),F(0)])
    goal_a = goal_p = F(0)
    signals = []
    for cell, animal, side, *waves in rows:
        a0,b0,a,b = map(F,waves)
        require(min(a0,b0,a,b)>0 and side in ("L","R"), "Eye values")
        require(animal and owners.setdefault(animal.upper(),(animal,cell))==(animal,cell),
                "Animal codes must be unique across cells")
        require((animal,side) not in seen, "Duplicate eye")
        seen.add((animal,side))
        w = F(1 if cell in ("A0","B1") else -1, numbers[cell]*counts[cell,animal])
        key = ("all",cell[0],cell[1],cell,animal,(animal,side))[MODES.index(mode)]
        # u_lo minimizes the signed a contribution. u_hi maximizes it.
        u_lo,u_hi = (min(U,a,b),-U) if w>0 else (-U,min(U,a,b))
        goal_a += w*a0
        goal_p += w*(b0-a0)
        v = blocks[key]
        v[0] += w*(b-a)
        v[1] += w*(a-u_lo)
        v[2] += w*(a-u_hi)
        signals.append((key,w,a0,b0,a,b,u_lo,u_hi))

    def endpoint(high):
        # Put every nonzero peak block at the lower endpoint of its signed
        # peak interval. Fill the remaining target in order of a per peak.
        h, costs, slopes = {}, {}, []
        remaining = goal_p
        for key,(p,lo,hi) in blocks.items():
            q = hi if high else lo
            costs[key] = q
            if p:
                h[key] = L if p>0 else H
                remaining -= p*h[key]
                slopes.append((q/p,key,p))
            else:
                h[key] = H if (q>0)==high else L
        if remaining<0:
            return None
        for _,key,p in sorted(slopes,key=lambda v:v[0],reverse=high):
            fill = min(remaining,abs(p)*(H-L))
            h[key] += fill/p
            remaining -= fill
        if remaining:
            return None
        return sum(costs[key]*value for key,value in h.items()),h

    low, high = endpoint(False), endpoint(True)
    if low is None or high is None or not low[0]<=goal_a<=high[0]:
        return False
    t = (goal_a-low[0])/(high[0]-low[0]) if low[0]<high[0] else F(0)
    # Interpolate h and h*u, then reconstruct and verify both wave changes.
    ca = cb = F(0)
    for key,w,a0,b0,a,b,u_lo,u_hi in signals:
        left, right = (1-t)*low[1][key], t*high[1][key]
        h = left+right
        u = (left*u_lo+right*u_hi)/h
        require(L<=h<=H and abs(u)<=U and min(a-u,b-u)>=0, "Witness domain")
        ca += w*(h*(a-u)-a0)
        cb += w*(h*(b-u)-b0)
    require(ca==cb==0, "Nonzero corrected interaction")
    return True


def examples():
    output = []
    def add(name, rows, G, U, mask):
        rows = [list(map(str,r)) for r in rows]
        expected = {m:solve(rows,str(G),str(U),m) for m in MODES}
        bits = "".join(str(int(x)) for x in expected.values())
        require(bits==mask,f"{name} expected {mask}, computed {bits}")
        output.append(dict(name=name,rows=rows,G=str(G),U=str(U),expected=expected))

    def four(*waves):
        return [[c,"m"+str(i+1),"L",*v] for i,(c,v) in enumerate(zip(CELLS,waves))]

    def mirror(rows):
        return [[c,m,s,b,a,d,e] for c,m,s,a,b,e,d in rows]

    # A rises, B falls. The cohort pools contain different mixes of A and B.
    drift = four((100,200,112,218),(100,200,112,218),
                 (100,200,88,182),(100,200,88,182))
    drift += [["A0","m5","R",100,200,112,218],["B1","m6","R",100,200,88,182]]
    add("background_mix",drift,1,0,"111111")
    add("additive_changes",four((100,200,112,218),(100,200,117,225),
                                (100,200,88,182),(100,200,93,189)),1,0,"111111")
    same = (100,200,100,200)
    double = (200,400,200,400)
    edge = (245,490,200,400)
    by_background = four(same,double,same,edge)
    by_cohort = four(same,same,double,edge)
    add("background_only_partition",by_background,"1.25",0,"010111")
    add("cohort_only_partition",by_cohort,"1.25",0,"001111")
    add("background_just_below",by_background,"1.249999",0,"000111")
    add("cohort_just_below",by_cohort,"1.249999",0,"000111")
    add("either_partition",four(same,double,double,(320,640,300,600)),"1.25",0,"011111")
    add("needs_cell",four(same,same,same,(120,240,100,200)),"1.25",0,"000111")
    add("peak_outside",four(same,same,same,(100,201,100,200)),1,100,"000000")
    add("gain_edge",four(same,same,same,(125,250,120,240)),"1.25",0,"111111")
    add("gain_below",four(same,same,same,(125,250,120,240)),"1.249999",0,"000111")
    unequal = four((190,390,100,300),double,double,double)
    unequal += [["A0","m5","R",190,390,300,500]]
    add("needs_animal",unequal,"1.125",0,"000011")
    unequal[-1][1] = "m1"
    add("needs_eye",unequal,"1.125",0,"000001")
    add("needs_eye_swapped",mirror(unequal),"1.125",0,"000001")
    add("needs_eye_reordered",unequal[::-1],"1.125",0,"000001")
    add("eye_offsets_stay_free",unequal,1,"2.5","111111")
    add("offset_below",unequal,1,"2.499999","000000")
    weighted = four(same,(100,200,110,210),same,same)
    weighted += [["A0","m1","R",*same],["A0","m5","R",100,200,120,220]]
    add("equal_animals",weighted,1,0,"111111")
    weighted[-1][-2:] = [130,230]
    add("equal_eyes_wrong",weighted,1,0,"000000")
    add("equal_animals_boundary",weighted,1,"1.25","111111")
    pos,neg = (10,15,10,15),(15,20,10,15)
    clip = four(("3.3","8.3",1,6),neg,neg,pos)
    clip += [["A0","m1","R","3.3","8.3",9,14]]
    for waves,rows in (("a",clip),("b",mirror(clip))):
        add(waves+"_clip_below",rows,1,"3.199999","000000")
        add(waves+"_clip_boundary",rows,1,"3.2","111111")
    require(len({d["name"] for d in output})==len(output),"Duplicate case name")
    return output


if __name__=="__main__":
    cases = examples()
    if sys.argv[1:]==["--print-json"]:
        print("[\n"+",\n".join(json.dumps(r,separators=(",",":")) for r in cases)+"\n]")
    else:
        require(not sys.argv[1:],"Use --print-json for regeneration")
        require(cases==json.loads(Path(__file__).with_name("cases.json").read_text(encoding="ascii")),
                "Stored fixtures differ")
        print(f"PASS {len(cases)} fictional tables, {len(cases)*len(MODES)} exact decisions")
