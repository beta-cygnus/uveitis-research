"""Independent four-cell calculation for the fictional example only."""
from fractions import Fraction as F
from itertools import product

SIGNS = (1,-1,-1,1)


def minimum(other, gain):
    """Each cell starts at (100,300) and ends at (100,100+peak)."""
    peaks = (170,190,other,200)
    # One free inverse gain and three at lower or upper endpoints.
    candidates = []
    for j in range(4):
        for endpoints in product((1/gain,gain), repeat=3):
            h = list(endpoints)
            h.insert(j,0)
            h[j] = -sum(s*x*p for s,x,p in zip(SIGNS,h,peaks))/(SIGNS[j]*F(peaks[j]))
            if 1/gain <= h[j] <= gain:
                signed = 100*sum(s*x for s,x in zip(SIGNS,h))/sum(h)
                # Explicit offsets attain the candidate and respect nonnegativity.
                offsets = [s*signed for s in SIGNS]
                if max(map(abs,offsets)) > 100:
                    raise ValueError("Outside the range proved for this fixture")
                for v in ([100]*4, [100+p for p in peaks]):
                    if sum(s*x*(amp-u) for s,x,amp,u in zip(SIGNS,h,v,offsets)):
                        raise ValueError("Witness mismatch")
                candidates.append(signed)
    if not candidates:
        return None
    if min(candidates)<=0<=max(candidates):
        return F(0)
    return min(map(abs,candidates))


def main():
    cases = [(180,F(0),1),(200,F(17900,8219),3),(160,F(3950,1839),2)]
    for other,expected,critical in cases:
        # Independent endpoint and zero-offset bounds for these three profiles.
        for g in ("1", "1.02", "1.03", "1.10", "1.414213", "1.414214", "1.732050", "1.732051"):
            gain=F(g)
            got=minimum(other,gain)
            pos,neg=370,190+other
            if (got is not None) != (gain**2*min(pos,neg)>=max(pos,neg)):
                raise ValueError("Peak boundary")
            if (got==0) != (gain**2>=critical):
                raise ValueError("Zero-offset boundary")
            if g=="1.10" and got!=expected:
                raise ValueError("Wrong minimum")
        print("Interaction",180-other,"uV, minimum U at G=1.10",str(expected),f"({float(expected):.6f} uV)")
    print("PASS 24 fictional four-cell settings and exact minimum shift checks")


if __name__=="__main__":
    main()
