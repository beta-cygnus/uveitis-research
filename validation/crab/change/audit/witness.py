"""Check two hypothetical, opposite eye assignments against the same Fig 1 summaries."""
from itertools import product
from math import sqrt

# Each entry is an unordered clinical-track pair written (A, B).
# First h rows have positive terminal structural scores on the right, held fixed.
# The final two pairs are bar top and upper SE cap rows in the 700x480 JPEG.
CASES = [
    (4, [(0,1), (.5,1), (0,2), (1,4)], [(.5,0), (3,0), (1,.5), (3,0)],
     (177,82), (216,151)),
    (1, [(0,.5), (0,0), (0,0), (0,0), (0,.5)], [(.5,0), (0,0), (0,0), (.5,0), (.5,0)],
     (404,391), (394,380)),
    (1, [(0,1), (0,0), (0,0), (0,.5), (0,1)], [(1,0), (0,0), (0,0), (0,.5), (.5,1)],
     (373,349), (362,331)),
]


def check(ok):
    if not ok:
        raise ValueError("Witness or calibration changed")


def match(pairs, mark):
    check(all(x in (0, .5, 1, 2, 3, 4) for row in pairs for x in row))
    scores = [(a+b)/2 for a,b in pairs]
    n = len(scores)
    mean = sum(scores)/n
    se = sqrt(sum((x-mean)**2 for x in scores)/(n*(n-1)))
    bar, cap = mark
    check(abs(424.5-209.25*mean-bar) <= 2)
    check(abs(424.5-209.25*(mean+se)-cap) <= 2)
    # Also match the separate bar-height and SE-length calibration of changes.py.
    height, length = {177:(248,95), 216:(209,64), 404:(20,14),
                      394:(31,13), 373:(52,24), 362:(63,31)}[bar]
    check(abs(209*mean-height) <= 2 and abs(209*se-length) <= 2)


def main():
    changes = []
    for h, early, late, p, q in CASES:
        check(len(early) == len(late))
        match(early,p)
        match(late,q)
        changes.extend((c-a,d-b) for (a,b),(c,d) in zip(early[:h], late[:h]))
    check(len(changes) == 6 and all(a>0 and b<0 for a,b in changes))
    check(sum(b<=-1 for a,b in changes) == 5)
    # Any single global orientation is sufficient for either extreme.
    # Allowing independent orientation per rat gives every intermediate count too.
    reachable = {sum(pair[i] < 0 for pair,i in zip(changes,bits))
                 for bits in product((0,1),repeat=6)}
    check(reachable == set(range(7)))
    # Mean heights alone force the 4-rat total to fall by 3 quarter units.
    for row, total in ((177,19), (216,16)):
        check([q for q in range(65) if abs(424.5-209.25*q/16-row) <= 4] == [total])
    print("PASS same bilateral records and terminal positives. All six rise or all six fall.")


if __name__ == "__main__":
    main()
