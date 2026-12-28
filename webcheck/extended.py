"""Compare three browser analyses with linked.py, persist.py and missing.py."""
import argparse
import importlib.util
import itertools
import json
from pathlib import Path
import random
import subprocess

HERE = Path(__file__).resolve().parent


def load(path):
    spec = importlib.util.spec_from_file_location(path.stem, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def fixtures(a, parity, root, missing_folder):
    rng = random.Random(9341)

    def example(folder):
        return (root / folder / "synthetic.csv").read_bytes().decode("ascii")

    # Reuse size limits, decimal boundaries, random order, missingness and rejections.
    for valid, args in parity.fixtures(a, example("archive")):
        yield (valid, valid), [*args, rng.randrange(5), str(rng.randrange(5))]
    for folder in ("intervals", "persistence"):
        for hidden, reader in itertools.product(range(5), repeat=2):
            yield (True, True), [example(folder), "0,7,14", "1", 1, "20", str(hidden), reader]

    # Every three-visit structural path, crossed with every clear/partial view path.
    rows = []
    states = list(itertools.product(range(5), ("clear,none", "partial,technical")))
    for n, seq in enumerate(itertools.product(states, repeat=3)):
        for j, (s, view) in enumerate(seq):
            rows.append(f"SYNTH_{n//2},{'LR'[n%2]},{j*7},{4-j},{s},{view},{(100,80,64)[j]},good")
    rng.shuffle(rows)
    sample = "\n".join([a.HEADER, *rows])
    for h, r, s in ((0, 0, 1), (1, 0, 1), (2, 1, 2), (4, 4, 4)):
        yield (True, True), [sample, "0,7,14", 1, s, 20, h, str(r)]

    # A third observation can be absent, unreliable, or clear without V or ERG.
    rows = []
    for n, last in enumerate((",,missing,absent", "2,,ungradable,unknown",
                              "2,3,partial,technical", ",1,clear,none", ",0,clear,none")):
        for i, side in enumerate("LR"):
            prefix = f"SYNTH_{n},{side},"
            erg = ("100,good", "100,poor", "0,good", ",missing", "100,good")[n]
            rows.extend((prefix + "0,4,0,clear,none," + erg,
                         prefix + f"7,3,1,clear,none,{80+i},good",
                         prefix + "14," + last + ",,missing"))
    yield (True, True), ["\n".join([a.HEADER, *rows]), "0,7,14", 1, 1, 20, 1, 1]

    for slot in (5, 6):
        for bad in ("", "00", "+1", "-0", "4.0", "1e0", "0\n", " 0", "NaN", "４",
                    "5", None, -1, 5, 1.5, True, False, [1], {}, parity.TOKEN):
            args = [example("intervals"), "0,7,14", 1, 1, 20, 1, 0]
            args[slot] = bad
            yield (False, True), args

    text = (missing_folder / "synthetic.csv").read_bytes().decode("ascii")
    yield (True, True), [text, "0,7,14", 1, "1", 20, 1, 0]
    # Every three-visit path through 0..4 and ungradable, including both missing
    # endpoints, shared interior grades and different functional eligibility.
    rows = []
    for n, path in enumerate(itertools.product("01234_", repeat=3)):
        for i, grade in enumerate(path):
            fields = ",ungradable,detachment" if grade == "_" else grade + ",clear,none"
            erg = ("0.000005,good", "0.000004,good", "0,good")[i]
            if i == 2 and n % 2:
                erg = ",missing"
            rows.append(f"SYNTH_{n//2},{'LR'[n%2]},{7*i},{4-2*i},{fields},{erg}")
    rng.shuffle(rows)
    text = "\n".join([a.HEADER, *rows])
    for rise, pct in itertools.product(range(1, 5), (20, 100)):
        yield (True, True), [text, "0,7,14", "2", rise, str(pct), 1, 0]


def reference(linked, persist, missing, args, index):
    a = linked.a
    text, schedule, *raw = args
    limits = [(1, 4), (1, 4), (1, 100)]
    if index == 0:
        limits += [(0, 4), (0, 4)]
    try:
        values = [a.integer(x, lo, hi) if type(x) is str else x
                  for x, (lo, hi) in zip(raw, limits)]
        data = text.encode("utf-8")
        if index == 0:
            return linked.run(data, schedule, *values)
        if index == 2:
            return missing.run(data, schedule, *values, archive=a)
        return persist.audit(data, schedule, *values, archive=a)
    except a.Invalid:
        return None


def run(options):
    root = options.root.resolve()
    linked = load(root / "intervals" / "linked.py")
    persist = load(root / "persistence" / "persist.py")
    missing_folder = options.missing or root / "missing"
    missing = load(missing_folder / "missing.py")
    parity = load(options.audit_parity)
    accepted = [0, 0, 0]
    cmd = [options.node, str(HERE / "extended.cjs"), str(options.library)]
    with subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE) as node:
        try:
            cases = fixtures(linked.a, parity, root, missing_folder)
            for n, ((uncertainty_ok, base_ok), args) in enumerate(cases, 1):
                valid = [uncertainty_ok, base_ok, base_ok]
                node.stdin.write((json.dumps(args, ensure_ascii=True) + "\n").encode("ascii"))
                node.stdin.flush()
                outputs = json.loads(node.stdout.readline())
                if len(outputs) != 3 or parity.TOKEN in json.dumps(outputs):
                    raise AssertionError(f"Response or privacy mismatch in fixture {n}")
                for i, response in enumerate(outputs):
                    expected = reference(linked, persist, missing, args, i)
                    if valid[i] != (expected is not None) or response["ok"] != valid[i]:
                        raise AssertionError(f"Acceptance mismatch in fixture {n}, method {i}")
                    if valid[i]:
                        if json.dumps(response["result"]) != json.dumps(expected):
                            raise AssertionError(f"Aggregate mismatch in fixture {n}, method {i}")
                        accepted[i] += 1
        finally:
            node.stdin.close()
        if node.wait(timeout=10):
            raise RuntimeError("Node helper failed.")
    for name, count in zip(("Uncertainty", "Persistence", "Missing structural grades"), accepted):
        print(f"PASS {name}: {count} complete aggregates and {n-count} rejections.")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--root", type=Path, default=HERE.parent,
                   help="trusted project folder containing archive, intervals, persistence and missing")
    p.add_argument("--missing", type=Path, help="optional separate folder with missing.py and synthetic.csv")
    p.add_argument("--audit-parity", type=Path, default=HERE / "parity.py")
    p.add_argument("--node", default="node")
    p.add_argument("--library", type=Path, default=HERE / "same-eye.js")
    run(p.parse_args())
