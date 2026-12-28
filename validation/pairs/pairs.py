"""Count label-compatible OCT pairs without loading any eye images, Python 3.10+."""
from argparse import ArgumentParser
from collections import Counter, defaultdict
import csv
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
import re
from urllib.parse import unquote
from zipfile import ZipFile

# Multiplicities of distinct eye histories from the published volume catalogue.
HIST = {
    "TX12": {(0,): 4, (0, 2): 3, (0, 6): 11, (0, 6, 14): 9, (0, 2, 6, 14): 2},
    "TX13": {(0,): 2, (7,): 1, (14,): 2, (0, 2): 4, (0, 7): 5, (2, 7): 1,
             (0, 2, 7): 1, (0, 7, 14): 6},
}
CAT = "7fb5af02d683397ec9cbd36fce3d6bd65c52c84460bd49490dfe89097e8a2a6a"
MEL = "9693bfbf85a11f3dcd837c8321f5a9303cc25b48aa2ca8f941a2680225a7f932"


def check(ok):
    if not ok:
        raise ValueError("Metadata or count differs from the audited version")


def key(name):
    exp, day, mouse, side = re.fullmatch(r"(TX\d+)_D(\d+)_([A-Z]\d+)([LR])", name).groups()
    return exp, mouse, side, int(day)


def histories(names):
    by_eye = defaultdict(list)
    for name in names:
        e, m, side, t = key(name)
        by_eye[e, m, side].append(t)
    return {k: sorted(times) for k, times in by_eye.items()}


def counts(series):
    times = list(series)
    pairs = [(a, b) for dates in times for a, b in combinations(dates, 2) if a != b]
    return (sum(map(len, times)), len(times), sum(len(set(x)) > 1 for x in times),
            sum(a == 0 for a, b in pairs), sum(len(set(x))-1 for x in times), len(pairs))


def verify_names(names):
    h = histories(names)
    actual = Counter((k[0], tuple(t)) for k, t in h.items())
    check(actual == {(e, t): n for e in HIST for t, n in HIST[e].items()})
    check(len({k[:2] for k in h}) == 26 and len({k[:2] for k in h if len(h[k]) > 1}) == 23)
    safe = [v for k, v in h.items() if k[:2] not in
            {("TX12","C1"), ("TX12","C2"), ("TX12","E4"), ("TX13","B3")}]
    check(counts(safe) == (87, 43, 34, 43, 44, 54))


def leaves(item):
    if "hasPart" not in item:
        yield item
    for child in item.get("hasPart", ()):
        yield from leaves(child)


def catalog(path, indexes):
    blob = path.read_bytes()
    check(sha256(blob).hexdigest() == CAT)
    groups, extra = defaultdict(dict), []
    for item in leaves(json.loads(blob)):
        if item.get("format") == "image/tiff":
            parent, name = item["id"].rsplit("/", 1)
            groups[parent][name] = item["sha1"]
        else:
            extra.append(item["id"].split("/")[-1])
    check(extra == ["README.txt"] and len(groups) == 120 and all(len(x)==512 for x in groups.values()))
    direct, nested, conflict, fingerprints = [], [], {}, defaultdict(list)
    for parent, files in groups.items():
        dirs = parent.split("/")
        name = dirs[2]
        if len(dirs) > 3:
            nested.append(name)
            continue
        direct.append(name)
        stems = {x.rsplit("_", 1)[0] for x in files}
        check(len(stems) == 1)
        stem = stems.pop()
        if name != stem:
            conflict[name] = stem
        fingerprints[tuple(files[f"{stem}_{i}.tif"] for i in range(512))].append(name)
        if indexes:
            page = (indexes/(name+".html")).read_text(encoding="utf8")
            links = re.findall(r'<a href="([^"]+\.tiff?)"', page, re.I)
            check(set(files) == {unquote(x) for x in links} and len(links)==512)
    check(conflict == {"TX12_D6_C2L": "TX12_D6_C1L"})
    check([set(g) for g in fingerprints.values() if len(g)>1] == [{"TX12_D14_E4R", "TX13_D7_B3L"}])
    verify_names(direct)
    # Counterexample only. Treat every nested group as a new visit-day instance
    # and then trust a conflicting filename. Neither shortcut identifies a cohort.
    inflated = direct+nested
    check(counts(histories(inflated).values())[-1] == 94)
    wrong = [conflict.get(n,n) for n in inflated]
    check(counts(histories(wrong).values())[-1] == 95)
    print("PASS source metadata, 113 direct and seven nested, numerical false matches 94 and 95")
    return set(direct)


def toolbox(path, names):
    check(sha256(path.read_bytes()).hexdigest() == MEL)
    rows = []
    with ZipFile(path) as z:
        tables = [x for x in z.namelist() if "folders" in x and x.endswith(".csv")]
        check(len(tables)==30)
        for fn in tables:
            reader = csv.reader(z.read(fn).decode("utf-8-sig").splitlines())
            check(next(reader)[0]=="D0")
            rows.extend(reader)
    labels = {x for row in rows for x in row}
    check(len(rows)==325 and len(labels)==94)
    check(sum(key(a)[:3]==key(b)[:3] for a,b in rows)==6)
    late = [(a,b) for a,b in rows if key(b)[3]==14]
    check(Counter(Counter(b for a,b in late).values())=={5:19})
    check(sum(key(a)[:3]==key(b)[:3] for a,b in late)==4)
    check(Counter(key(b)[3] for a,b in rows)=={2:115, 6:50, 7:65, 14:95})
    check(len(names & labels)==60)
    union = histories(names | labels)
    check(len({k[:2] for k in union})==37 and len({k[:2] for k in union if len(union[k])>1})==29)
    check(counts(union.values())[-1]==96)
    print("PASS classification only, 95 D14 rows for 19 labels, 34 additional names, 96 nominal union pairs")


def pilot(root):
    def rows(name):
        with (root/"data"/(name+".csv")).open(encoding="utf-8-sig", newline="") as f:
            return list(csv.DictReader(f))
    names = {r["folder"] for r in rows("inventory")}
    verify_names(names)
    seen = set()
    for filename, n in (("paired",19), ("fellow_paired",14), ("temporal_paired",15)):
        table = rows(filename)
        check(len(table)==n)
        for row in table:
            exp, mouse = row["mouse"].split("-")
            d, eye = int(row["followup"]), row["eye"]
            for day in (0,d):
                check(f"{exp}_D{day}_{mouse}{eye}" in names)
            seen.add((exp,mouse,eye,d))
    check(len(seen)==48)
    print("PASS prior local pilot, 48 distinct baseline comparisons")
    return names


def main():
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("--catalog", type=Path, help="Bristol archive metadata JSON only")
    cli.add_argument("--indexes", type=Path, help="optional local directory of 113 listing HTML files")
    cli.add_argument("--pilot", type=Path, help="optional prior OCT-Pilot root")
    cli.add_argument("--toolbox", type=Path, help="optional local Mellak Zenodo release ZIP")
    args = cli.parse_args()
    series = [dates for group in HIST.values() for dates,n in group.items() for _ in range(n)]
    check(counts(series)==(113,51,42,61,62,84))
    check(counts([[t for t in dates if t!=6] for dates in series])[-1]==49)
    print("volumes, eyes, repeated eyes, baseline pairs, adjacent observed pairs, all pairs")
    for e, group in HIST.items():
        print(e, counts([dates for dates,n in group.items() for _ in range(n)]))
    print("Both",counts(series),"/ exact 0,2,7,14 days only, 49 pairs")
    if args.indexes and not args.catalog:
        cli.error("--indexes requires --catalog")
    names = catalog(args.catalog, args.indexes) if args.catalog else None
    if args.pilot:
        other = pilot(args.pilot)
        check(names is None or names == other)
        names = other
    if args.toolbox:
        if not names:
            cli.error("--toolbox requires --catalog or --pilot")
        toolbox(args.toolbox, names)


if __name__ == "__main__":
    main()
