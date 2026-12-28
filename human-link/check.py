"""Check aggregate counts only. Python 3.10+, offline, no file or record inputs."""
from fractions import Fraction as F
from itertools import product


# Missaka 2023, section 9.3. Keys: anterior reactivation M3-12, fundus fibrosis M12.
# Values: normal, subnormal, unavailable ffERG at M12, in eyes.
COUNTS = {
    (False, False): (12, 19, 0),
    (False, True): (0, 9, 0),
    (True, False): (3, 9, 3),
    (True, True): (0, 10, 1),
}
# Among the two designated sides, observed counts in the categories
# (no reactivation and both findings, no reactivation and other, reactivation).
RIGHT, LEFT = (5, 15, 13), (4, 16, 13)


def bilateral(rows, cols):
    """All aggregate pairings of three eye categories by side. No unique linking."""
    if sum(rows) != sum(cols) or min(*rows, *cols) < 0:
        raise ValueError("Inconsistent margins")
    # Fix the top left 2x2 counts, then all remaining cells are determined.
    ranges = [range(min(i, j) + 1) for i in rows[:2] for j in cols[:2]]
    for a,b,d,e in product(*ranges):
        c,f = rows[0]-a-b, rows[1]-d-e
        g,h = cols[0]-a-d, cols[1]-b-e
        i = rows[2]-g-h
        if min(c,f,g,h,i) >= 0:
            yield ((a,b,c),(d,e,f),(g,h,i))


def people(rows, cols):
    # Person-level definitions are hypothetical summaries, not study labels.
    all_counts = set()
    for m in bilateral(rows, cols):
        eligible = sum(rows)-m[2][2]       # at least one eye without reactivation
        joint = rows[0]+cols[0]-m[0][0]   # either such eye has both findings
        both = sum(row[0]+row[1] for row in m[:2])
        both_joint = both-m[1][1]         # both eyes eligible, at least one joint
        all_counts.add((joint, eligible, both_joint, both))
    return all_counts


def run():
    def number(recur=None, fibrosis=None):
        return sum(sum(v) for (r,f), v in COUNTS.items()
                   if (recur is None or recur == r) and (fibrosis is None or fibrosis == f))

    assert number() == 66 and (number(True),number(False)) == (26,40)
    assert number(fibrosis=True) == 20
    assert tuple(map(sum,zip(*COUNTS.values()))) == (15,47,4)
    assert sum(RIGHT) == sum(LEFT) == 33
    assert tuple(map(sum,zip(RIGHT,LEFT))) == (COUNTS[False,True][1],number(False,False),number(True))
    assert COUNTS[False,True] == (0,9,0) and COUNTS[False,False][-1] == 0
    for r in (False, True):
        _, events, unknown = COUNTS[r,True]
        print(f"Reactivation {r}, eyes with fibrosis and subnormal ERG "
              f"{events} to {events+unknown} / {number(r)} including unassessed ERG")
    pairs = people(RIGHT, LEFT)
    def extrema(xs):
        return min(xs), max(xs)
    ranges = [extrema(col) for col in zip(*pairs)]
    p = extrema({F(a,b) for a,b,_,_ in pairs})
    q = extrema({F(c,d) for _,_,c,d in pairs})
    assert ranges[:2] == [(5,9),(20,33)]
    assert p == (F(5,33),F(9,20)) and q == (0,1)
    print("No anterior reactivation in at least one eye, people with a joint finding "
          f"{ranges[0][0]} to {ranges[0][1]}, eligible {ranges[1][0]} to {ranges[1][1]}")
    print(f"Possible fractions by person, either eligible eye {p[0]} to {p[1]}, "
          f"both eyes required eligible {q[0]} to {q[1]}")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run with assertions enabled")
    run()
