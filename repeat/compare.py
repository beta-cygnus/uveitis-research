"""Same eye over time, fellow eye at one visit and change in their ratio."""
from hashlib import sha256
from itertools import product
import argparse
import csv
from read import HERE, LEVELS, require, table, save

DIGEST = "b30b483f23221899f5bd219b5429f1f6ddf7f11d8c445ab54f11ab4c6cb05fb1"
LINKS = ('key', 'name', 'stable')
CUTS = (0, 10, 20, 25, 30)


def get_data():
    text = (HERE / "pairs.csv").read_text(encoding="utf8")
    require(sha256(text.encode()).hexdigest() == DIGEST, "Unexpected projection")
    return [{k: (x if k == "strength" else int(x)) for k, x in r.items()}
            for r in csv.DictReader(text.splitlines())]


def hit(num, denom, cut):
    require(0 <= cut < 100 and num > 0 and denom > 0, "Require positive measurements")
    return num < denom if cut == 0 else 100*num <= (100-cut)*denom


def flags(r0, l0, r1, l1, cut):
    return tuple((hit(y, x, cut), hit(y, q, cut), hit(y*p, q*x, cut))
                 for x, p, y, q in ((r0, l0, r1, l1), (l0, r0, l1, r1)))


def join(data, link):
    require(link in LINKS, link)
    out = {}
    for row in data:
        if link == "stable" and row["rank"] in (3, 4):
            continue
        animal = row["name_rank" if link == "name" else "rank"]
        key = animal, row["block"], row["strength"]
        require(key not in out, "Duplicate key")
        out[key] = row
    require(len(out) == len(LEVELS)*3*(3 if link == "stable" else 5), "Incomplete cohort")
    return out


def counts(cohort, start, strength, cut):
    animal_ids = sorted({k[0] for k in cohort})
    all_flags, delays = [], []
    for i in animal_ids:
        a, b = [cohort[i, t, strength] for t in (start, start+1)]
        delays.append(b["day"]-a["day"])
        r0, l0, r1, l1 = (t[s+"_uV_x100"] for t in (a, b) for s in ("R", "L"))
        all_flags.append(flags(r0, l0, r1, l1, cut))
    pattern = {"n_"+bits: 0 for bits in ("000", "001", "010", "011", "100", "101", "110", "111")}
    for two in all_flags:
        for bits in two:
            pattern["n_"+"".join(str(int(x)) for x in bits)] += 1
    out = dict(rabbits=len(animal_ids), day_min=min(delays), day_max=max(delays))
    for j, field in enumerate(("temporal", "fellow", "ratio")):
        values = [sum(side[j] for side in pair) for pair in all_flags]
        out[field] = sum(values)
        out[field+"_animals"] = sum(x > 0 for x in values)
        out[field+"_both"] = sum(x == 2 for x in values)
        out[field+"_loo_min"] = sum(values)-max(values)
        out[field+"_loo_max"] = sum(values)-min(values)
    for j, method in enumerate(("fellow", "ratio"), 1):
        out[method+"_and_temporal"] = sum(side[0] and side[j] for pair in all_flags for side in pair)
        diff = [sum(side[0] != side[j] for side in pair) for pair in all_flags]
        out[method+"_disagree"] = sum(diff)
        out[method+"_disagree_animals"] = sum(x > 0 for x in diff)
    return dict(out, **pattern)


def results(data):
    out = []
    for link in LINKS:
        cohort = join(data, link)
        for start, strength, cut in product((1, 2), LEVELS, CUTS):
            key = dict(link=link, first_block=start, strength=strength, cutoff=cut)
            out.append(dict(key, **counts(cohort, start, strength, cut)))
    return out


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--write", action="store_true")
    args = cli.parse_args()
    output = results(get_data())
    save("comparison.csv", table(output), args.write)
    print(len(output), "conditional comparisons. For 3 cd s/m^2 and 20 percent:")
    for r in output:
        if r["strength"] == '3' and r["cutoff"] == 20:
            print(*(r[k] for k in ("link", "first_block", "rabbits", "temporal", "fellow", "ratio",
                                   "fellow_and_temporal", "ratio_and_temporal")))


if __name__ == "__main__":
    main()
