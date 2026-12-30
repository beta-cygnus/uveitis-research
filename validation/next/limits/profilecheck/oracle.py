"""Independent exact endpoint enumeration for small fictional grouped ERG profiles."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from itertools import product
import json
from pathlib import Path
import sys

MODES = ("eye", "animal", "group", "common")
HERE = Path(__file__).resolve().parent


def require(ok, message):
    if not ok:
        raise ValueError(message)


def turn(a, b, c):
    return (b[0]-a[0])*(c[1]-a[1]) - (b[1]-a[1])*(c[0]-a[0])


def hull(points):
    pts = sorted(set(points))
    if len(pts) < 3:
        return pts

    def chain(seq):
        out = []
        for pt in seq:
            while len(out) > 1 and turn(out[-2], out[-1], pt) <= 0:
                out.pop()
            out.append(pt)
        return out[:-1]

    return chain(pts) + chain(reversed(pts))


def contains(poly, target):
    if len(poly) == 1:
        return poly[0] == target
    if len(poly) == 2:
        a,b = poly
        return a <= target <= b and turn(a,b,target) == 0
    return all(turn(poly[i-1], poly[i], target) >= 0 for i in range(len(poly)))


def solve(rows, G, U, mode):
    G,U = F(G), F(U)
    require(mode in MODES and G >= 1 and U >= 0, "Model parameters")
    seen = set()
    counts = Counter((r[0],r[1]) for r in rows)
    animals = Counter(g for g,_ in counts)
    require(set(animals) == {"R","V"}, "Expected two groups")
    blocks = defaultdict(list)
    goal_a = goal_b = F(0)
    for g,animal,side,*waves in rows:
        a0,b0,a1,b1 = map(F,waves)
        ident = (g,animal,side)
        require(side in ("L","R") and ident not in seen and min(a0,b0,a1,b1)>0, "Profile")
        seen.add(ident)
        weight = F(1 if g=="V" else -1, animals[g]*counts[g,animal])
        goal_a += weight*a0
        goal_b += weight*b0
        key = ident[:{"eye":3, "animal":2, "group":1, "common":0}[mode]]
        blocks[key].append((weight,a1,b1))

    poly = [(F(0), F(0))]
    for block in blocks.values():
        ends = []
        for w,a,b in block:
            ends.append([(w*(a-u), w*(b-u)) for u in {-U,min(U,a,b)}])
        corners = []
        for choices in product(*ends):
            x,y = map(sum, zip(*choices))
            corners.extend((h*x,h*y) for h in {1/G,G})
        region = hull(corners)
        poly = hull((a+c,b+d) for (a,b),(c,d) in product(poly,region))
    return contains(poly, (goal_a,goal_b))


def examples():
    output = []

    def add(name, rows, G, U, mask):
        data = [list(map(str,r)) for r in rows]
        expected = {m:solve(data,str(G),str(U),m) for m in MODES}
        bits = "".join(str(int(ok)) for ok in expected.values())
        require(bits == mask, f"{name} expected {mask}, found {bits}")
        output.append(dict(name=name, rows=data, G=str(G), U=str(U), expected=expected))

    def pair(r,v):
        return [["R","A1","L",*r], ["V","B1","L",*v]]

    def swap_waves(rows):
        return [[g,m,s,b,a,d,c] for g,m,s,a,b,c,d in rows]

    def reverse(rows):
        return [["V" if g=="R" else "R",m,s,*w] for g,m,s,*w in rows]

    def mirror(rows):
        return [[g,m,"R" if s=="L" else "L",*w] for g,m,s,*w in rows]

    def scale(rows, k):
        return [[g,m,s,*(x*k for x in w)] for g,m,s,*w in rows]

    # The two separate strengths in the fictional handoff.
    for index,(x,y,p,q) in enumerate([
            ((100,300),(300,500),(108,324),(276,460)),
            ((150,400),(350,700),(162,432),(322,644))], 1):
        name = f"demo_step{index}_"
        data = [["R","A1","L",*x,*x],["R","A2","L",*y,*y],
                ["V","B1","L",*x,*p],["V","B2","L",*y,*q]]
        for suffix,rows in [("zero",data), ("reordered",data[::-1]), ("mirrored",mirror(data)),
                            ("swapped_arms",reverse(data)), ("negative_peak",swap_waves(data)),
                            ("rescaled",scale(data,10)),
                            ("crossed",data[:2]+[["V","B1","L",*x,*q],["V","B2","L",*y,*p]])]:
            add(name+suffix,rows,"1.10","0","1100")
        bilateral = [[g,m[0]+"1",("L" if m[1]=="1" else "R"),*w] for g,m,s,*w in data]
        add(name+"bilateral",bilateral,"1.10","0","1000")
        add(name+"bilateral_mirror",mirror(bilateral),"1.10","0","1000")
        add(name+"below",data,"1.10","3.999999" if index==1 else "2.348993","1100")
        add(name+"at_or_above",data,"1.10","4" if index==1 else "2.348994",
            "1111" if index==1 else "1110")
        add(name+"tight_gain",data,"1.01","0","0000")

    # Nonnegative correction is active at u = min(a1,b1). Negative and zero P are valid.
    for sign,(x,y,z) in {"positive":((4,6),(1,3),(1,3)),
                         "negative":((6,4),(3,1),(3,1)),
                         "zero":((4,4),(1,1),(1,1))}.items():
        rows = pair(x+z,y+z)
        add(sign+"_ignoring_cap_would_fit",rows,1,"1.5","0000")
        add(sign+"_near_cap",rows,1,"1.999999","0000")
        add(sign+"_at_cap",rows,1,2,"1111")
        add(sign+"_at_cap_swapped",reverse(rows),1,2,"1111")
    mixed = [["R","A1","L",4,6,1,3], ["V","B1","L",1,3,1,3], ["V","B1","R",1,3,3,5]]
    add("individual_caps_below",mixed,1,"2.333333","0000")
    add("individual_caps_above",mixed,1,"2.333334","1111")
    add("individual_caps_negative",swap_waves(mixed),1,"2.333334","1111")

    # Exact gain ceiling, interior point, uncorrectable signed peak, equal nonzero changes.
    boundary = pair((100,200,100,200),(100,200,121,242))
    add("gain_boundary",boundary,"1.10",0,"1110")
    add("gain_just_below",boundary,"1.099999",1000,"0000")
    add("gain_boundary_negative",swap_waves(boundary),"1.10",0,"1110")
    add("gain_common_impossible",boundary,2,1000,"1110")
    add("interior",pair((10,20,10,20),(10,20,11,21)),"1.25",2,"1111")
    add("opposite_peak",pair((1,4,1,4),(1,4,4,1)),2,1000,"0000")
    add("zero_peak_contrast",pair((10,10,3,3),(20,20,13,13)),1,0,"1111")
    add("same_biological_change",pair((10,30,12,28),(20,25,22,23)),1,0,"1111")

    # Equal weight per animal, including one bilateral and one unilateral animal.
    mixed_n = [["R","A1","L",10,20,10,20],["R","A1","R",10,20,10,20],
               ["R","A2","R",10,20,30,40],["V","B1","L",10,20,20,30]]
    add("animal_weighting",mixed_n,1,0,"1111")
    add("animal_weighting_mirrored",mirror(mixed_n),1,0,"1111")
    naive = mixed_n[:2]+[["R","A2","R",10,20,40,50],mixed_n[-1]]
    add("naive_equal_eye_only",naive,1,0,"0000")
    add("naive_just_below",naive,1,"2.499999","0000")
    add("naive_boundary",naive,1,"2.5","1111")
    cancels = [["R","A1","L",2,2,2,2], ["V","B1","R",1,3,2,6], ["V","B1","L",3,1,6,2]]
    add("opposite_signs_same_mouse",cancels,1,1,"1111")
    add("opposite_signs_same_mouse_below",cancels,1,"0.999999","0000")
    require(len(set(r["name"] for r in output)) == len(output), "Repeated name")
    return output


def main():
    data = examples()
    if sys.argv[1:] == ["--print-json"]:
        print("[\n"+",\n".join(json.dumps(d,separators=(",",":")) for d in data)+"\n]")
        return
    require(not sys.argv[1:], "Use --print-json for regeneration")
    require(data == json.loads((HERE/"cases.json").read_text(encoding="ascii")), "Fixture mismatch")
    print(f"PASS {len(data)} fictional profiles, {len(data)*4} exact gain-mode results")


if __name__ == "__main__":
    main()
