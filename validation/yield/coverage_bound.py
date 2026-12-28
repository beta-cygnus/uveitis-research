"""Finite pair coverage limits. Independent binary or signed count inputs, no records."""
from argparse import ArgumentParser
from itertools import product


def unresolved(total, *counts):
    if total < 1 or min(counts) < 0 or sum(counts) > total:
        raise ValueError("Total must be positive and cover all nonnegative counts")
    return total - sum(counts)


def needed(shortfall, capacity):
    return max(0, shortfall) if shortfall <= capacity else None


def binary(total, yes, no, target):
    u = unresolved(total, yes, no)
    if not 1 <= target <= total:
        raise ValueError("Target must be a count between one and total")
    return (yes, yes+u, needed(target-yes, u), needed(total-target+1-no, u))


def signed(total, plus, minus, ties):
    u = unresolved(total, plus, minus, ties)
    d = plus-minus
    return d-u, d+u, needed(u+1-d, 2*u), needed(u+1+d, 2*u)


def check(ok):
    if not ok:
        raise ValueError("Arithmetic check failed")


def replay():
    # Enumerate all small assignments and compare both bounds and decision rules.
    for n in range(1, 6):
        for a, b, t in product(range(n+1), repeat=3):
            u = n-a-b-t
            if u < 0:
                continue
            lo, hi, pos, neg = signed(n, a, b, t)
            complete = [a-b+sum(row) for row in product((-1, 0, 1), repeat=u)]
            check((lo, hi) == (min(complete), max(complete)))
            for further in range(u+1):
                for row in product((-1, 0, 1), repeat=further):
                    new = a-b+sum(row)
                    check((pos is not None and further+sum(row) >= pos) == (new > u-further))
                    check((neg is not None and further-sum(row) >= neg) == (-new > u-further))
            if t:
                continue
            for k in range(1, n+1):
                lo, hi, sy, sn = binary(n, a, b, k)
                complete = [a+sum(row) for row in product((0, 1), repeat=u)]
                check((lo, hi) == (min(complete), max(complete)))
                for i in range(u+1):
                    check((sy is not None and i >= sy) == (a+i >= k))
                    check((sn is not None and i >= sn) == (n-b-i < k))
    check(binary(95,31,12,48) == (31,83,17,36))
    check(binary(95,43,0,48) == (43,95,5,48))
    check(binary(95,0,31,10) == (0,64,10,55))
    check(binary(95,0,43,10) == (0,52,10,43))
    check(signed(95,31,0,0) == (-33,95,34,96))
    check(signed(95,43,0,0) == (-9,95,10,96))
    print("PASS finite bounds, 95-pair examples and all small assignment checks")


def main():
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("--total", type=int, default=95)
    group = cli.add_mutually_exclusive_group()
    group.add_argument("--binary", type=int, nargs=2, metavar=("YES","NO"))
    group.add_argument("--signed", type=int, nargs=3, metavar=("POS","NEG","TIE"))
    cli.add_argument("--target", type=int, help="Minimum yes count, default strict majority")
    args = cli.parse_args()
    if not args.binary and args.target is not None:
        cli.error("--target requires --binary")
    if not args.binary and not args.signed:
        if args.total != 95:
            cli.error("--total requires --binary or --signed")
        replay()
        return
    try:
        if args.binary:
            k = args.total//2+1 if args.target is None else args.target
            a, b, x, y = binary(args.total, *args.binary, k)
            print(f"Possible yes counts {a} to {b} of {args.total}. Target >= {k}.")
            print("Further yes needed to confirm", x, "/ further no needed to rule out", y)
        else:
            a, b, x, y = signed(args.total, *args.signed)
            print(f"Possible signed total {a} to {b} over {args.total} pairs.")
            print("Further 2*positive + ties needed for positive direction", x)
            print("Further 2*negative + ties needed for negative direction", y)
        print("0 means already established. None means impossible.")
    except ValueError as e:
        cli.error(str(e))


if __name__ == "__main__":
    main()
