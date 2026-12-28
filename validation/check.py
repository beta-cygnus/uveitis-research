"""Independent checks from rounded published aggregates. No network or inputs."""
from fractions import Fraction as F


# Just et al., Tables 2 and 3. Kappa * 100, categories in 0.01 percentage points.
MARGINS = [
    (84, [3353,2849,59,2611,1128], [3561,2878,59,2552,950]),
    (91, [3273,2553,1652,2523], [3243,2583,1682,2492]),
    (89, [4592,1994,483,2931], [4381,2145,332,3142]),
    (91, [4804,1934,211,3051], [4713,2024,211,3051]),
    (89, [6147,917,122,2813], [6177,1009,92,2722]),
]


def integers(n, values):
    # Round each published fraction out to the nearest integer endpoints.
    lo = [((2*v-1)*n+19999)//20000 for v in values]
    hi = [(2*v+1)*n//20000 for v in values]
    return lo if lo == hi and sum(lo) == n else None


def check_color():
    midpoints = [n for n in range(1,501) if 2511*27 <= 200*n <= 2513*27]
    assert midpoints == [339]  # 12.56 +/- .005 lesions per eye for 27 eyes
    for (k,x,y),target in zip(MARGINS,[337,333,331,331,327]):
        possible = [n for n in range(1,501) if integers(n,x) and integers(n,y)]
        assert possible == [target]
        if k != 84:
            continue
        n = target
        a,b = integers(n,x),integers(n,y)
        den = n**2 - sum(i*j for i,j in zip(a,b))
        m = [v for v in range(n+1) if abs(100*(den-v*n)-k*den)*2 <= den]
        assert m == [38,39,40]
        # Binary mismatch has the parity of the sum of invisible margins.
        hidden = [h for h in range(min(a[0],b[0])+1) if a[0]+b[0]-2*h <= max(m)]
        assert (min(hidden),max(hidden)) == (97,113)
        # Construct illustrative tables reaching both extrema. These are
        # mathematical witnesses, never reconstructed individual ratings.
        for table in [
                [[97,16,0,0,0],[15,81,0,0,0],[0,0,2,0,0],
                 [2,0,0,86,0],[6,0,0,0,32]],
                [[113,0,0,0,0],[1,80,0,15,0],[0,0,2,0,0],
                 [0,17,0,71,0],[6,0,0,0,32]]]:
            assert list(map(sum,table)) == a and list(map(sum,zip(*table))) == b
            assert n-sum(row[i] for i,row in enumerate(table)) in m
        assert n-min(hidden) == 240  # At least one reader could see the lesion.
        pe = sum((2*i-1)*(2*j-1) for i,j in zip(x,y))
        max_mismatch = F(33,200)*(1-F(pe,20000**2))
        low_joint = 1 - (F(x[0]+y[0]+1,10000)+max_mismatch)/2
        assert max_mismatch < F(1191,10000) and low_joint > F(5947,10000)


def check_binary():
    # Abbasgholizadeh et al. Assume no reclassification of agreed cases.
    n = 138
    outcomes = set()
    for a in range(8):
        for b in range(n-a+1):
            for c in range(n-a-b+1):
                if a+b+c < 7:
                    continue
                d = n-a-b-c
                den = (a+b)*(b+d)+(a+c)*(c+d)
                if den and 265*den <= 2000*(b+c)*n <= 267*den:
                    outcomes.add((a,b,c,d))
    assert outcomes == {(7,0,2,129),(7,1,1,129),(7,2,0,129)}


if __name__ == "__main__":
    check_color()
    check_binary()
    print("Verified conditional agreement limits and lesion denominators.")
