"""Replay the five arithmetic examples with the offline window report.

From the project root run python -B validation/ward/alt/demo.py.
One fictional side per invented animal, placeholder days 1 and 2, and the
three other component grades are bookkeeping choices. No source eyes are
assigned or linked. No inference about consecutive Ward visits is intended.
Without vitreous, views or ERGs, corroboration and function cannot be tested.
"""
import argparse
from collections import Counter
import csv
from itertools import product
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory


def write_example(folder, swaps):
    totals = ([5]*8 + [4]*3 + [6,6,16],
              [5]*4 + [12,13,13,13] + [5,7,12] + [15]*3)
    initial = [1]*4 + [2]*4 + [1,1,1,3,3,4]
    later = initial.copy()
    for i in range(swaps):
        later[i], later[i+4] = later[i+4], later[i]
    assert Counter(initial) == Counter(later) == {1:7, 2:4, 3:2, 4:1}
    with (
        (folder/"roster.csv").open("w", newline="", encoding="ascii") as roster,
        (folder/"scores.csv").open("w", newline="", encoding="ascii") as scores,
    ):
        eyes, grades = csv.writer(roster), csv.writer(scores)
        eyes.writerow(["study","animal","eye"])
        grades.writerow("study animal eye day scan vitreous disc vessel tissue structure".split())
        for i in range(14):
            key = ("FICTION",f"Demo{i+1:02d}","L")
            eyes.writerow(key)
            for day, s in enumerate((initial[i], later[i]), 1):
                other = next(x for x in product(range(1,5), repeat=3)
                             if sum(x)+s == totals[day-1][i])
                grades.writerow([*key,day,f"DemoScan{i+1}_{day}","",*other,s])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--report", type=Path,
                        default=Path(__file__).resolve().parents[3]/"window"/"report.py")
    report = parser.parse_args().report
    if not __debug__:
        raise SystemExit("Run with Python assertions enabled.")
    for j in range(5):
        with TemporaryDirectory() as d:
            write_example(Path(d), j)
            result = json.loads(subprocess.check_output(
                [sys.executable,"-B",str(report),d,"--days","1,2","--endpoint","NONE"]))
        assert result["source_rows"] == {"scores":28,"views":0,"erg":0}
        stable = result["fundus"]["stable"]
        assert stable["roster"] == [4,4] and stable["recorded_rise"] == [j,j]
        assert stable["by_reader"]["not_comparable"] == [j,j]
        for block in result["fundus"].values():
            assert all(block[k] == [0,0] for k in
                       ("clear_pairs","corroborated","also_v_fall","qualified_on_v","all_three"))
        absent = result["vitreous"]["unknown"]
        assert absent["roster"] == absent["recordings"]["missing"] == [14,14]
        assert absent["corroboration"]["unresolved"] == [j,j]
        assert result["sensitivity"]["risk_difference"] is None
        print(f"Fictional example {j}: 4 unchanged totals, {j} recorded rises. "
              "Independent confirmation and ERG unavailable.")


if __name__ == "__main__":
    main()
