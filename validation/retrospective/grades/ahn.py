"""Replay the paired-eye check from the public S1 workbook, or verify aggregates."""
import argparse
import hashlib
import json
from pathlib import Path
from statistics import correlation, mean, median, stdev
from xml.etree import ElementTree as ET
from zipfile import ZipFile

SOURCE = "https://doi.org/10.1371/journal.pone.0180109.s008"
DIGEST = "aa3d272fd868078f98365cc95950eba85407995238820518afc919490dba3b49"
HEADERS = [
    "Inflammation grade (1: 1+, 2:2+, 3:3+, 4:4+)",
    "Subfoveal choroidal thickness in uveitic eyes before treatment (um)",
    "Subfoveal choroidal thickness in contralateral eyes before treatment",
    "Relative choroidal thickening (um)",
    "Subfoveal choroidal thickness in uveitic eyes after treatment",
]
HERE = Path(__file__).resolve().parent


def check(ok, message):
    if not ok:
        raise ValueError(message)


def read_original(book):
    check(hashlib.sha256(book.read_bytes()).hexdigest() == DIGEST, "Source digest changed")
    with ZipFile(book) as archive:
        strings = ET.fromstring(archive.read("xl/sharedStrings.xml"))
        labels = ["".join(t.text or "" for t in s.iterfind(".//{*}t")) for s in strings]
        sheet = ET.fromstring(archive.read("xl/worksheets/sheet1.xml")).find("{*}sheetData")
        values = []
        for row in sheet:
            data = {}
            for cell in row.findall("{*}c"):
                text = cell.findtext("{*}v", "")
                if not text:
                    continue
                col = cell.attrib["r"].rstrip("0123456789")
                check(col in "ABCDE" and len(col) == 1 and col not in data, "Unexpected column")
                data[col] = labels[int(text)] if cell.get("t") == "s" else int(text)
            if not data:
                continue
            if row.get("r") == "1":
                check([data[k] for k in "ABCDE"] == HEADERS, "Unexpected headings")
                continue
            check(set(data) in (set("ABCD"), set("ABCDE")), "Incomplete baseline")
            a, b, c, d, e = [data.get(k) for k in "ABCDE"]
            check(1 <= a <= 4 and d == b-c and min(b, c) > 0, "Invalid baseline")
            check(e is None or e > 0, "Missingness must be blank")
            values.append((a, b, c, d, e))
    return values


def summary(rows):
    change = [e-b for _, b, _, _, e in rows]
    proxy = [c-b for _, b, c, _, _ in rows]
    result = {
        "paired":len(change),
        "thinner":sum(x < 0 for x in change),
        "thicker":sum(x > 0 for x in change),
        "mean_change_um":round(mean(change), 2),
        "median_change_um":median(change),
        "opposite":sum(x*y < 0 for x, y in zip(change, proxy)),
        "same_nonzero_direction":sum(x*y > 0 for x, y in zip(change, proxy)),
        "median_abs_proxy_error_um":median(abs(x-y) for x, y in zip(change, proxy)),
    }
    return result


def compute(data):
    complete = [r for r in data if r[4] is not None]
    unique = list(dict.fromkeys(complete))
    def stats(rows, i):
        x = [r[i] for r in rows]
        return [round(mean(x), 1), round(stdev(x), 1)]
    def assoc(col):
        return round(correlation([r[0] for r in data], [r[col] for r in data]), 3)
    return {
        "source":SOURCE, "sha256":DIGEST,
        "baseline":len(data), "missing_after":len(data)-len(complete),
        "grades_1_to_4":[sum(r[0] == i for r in data) for i in range(1, 5)],
        "paired_grades_1_to_4":[sum(r[0] == i for r in complete) for i in range(1, 5)],
        "baseline_mean_sd_um":[stats(data, 1), stats(data, 2)],
        "paired_mean_sd_um":[stats(complete, 1), stats(complete, 4)],
        "grade_correlations":[assoc(1), assoc(3)],
        "as_deposited":summary(complete),
        "identical_values_counted_once":summary(unique),
        "opposite_beyond_um":{
            str(t):sum((e-b)*(c-b) < 0 and min(abs(e-b), abs(c-b)) > t
                       for _, b, c, _, e in complete)
            for t in (0, 5, 10)
        }
    }


def audit(a):
    check(a["source"] == SOURCE and a["sha256"] == DIGEST, "Source")
    x, y = a["as_deposited"], a["identical_values_counted_once"]
    check(a["baseline"] == sum(a["grades_1_to_4"]) == 44, "Baseline denominator")
    check(a["missing_after"] == 9 and x["paired"] == sum(a["paired_grades_1_to_4"]) == 35,
          "Follow-up denominator")
    check(a["baseline_mean_sd_um"] == [[266.6, 73.4], [238.7, 61.5]], "Published baseline")
    check(a["paired_mean_sd_um"] == [[262.5, 66.9], [239.5, 61.0]], "Published paired results")
    check(a["grade_correlations"] == [0.235, 0.341], "Published correlations")
    check([x[k] for k in ("thinner","thicker","opposite","same_nonzero_direction")] ==
          [29, 5, 7, 27], "Directions")
    check((x["mean_change_um"], x["median_change_um"], x["median_abs_proxy_error_um"]) ==
          (-23, -13, 19), "Changes")
    check(y["paired"] == 34 and y["opposite"] == 7 and y["median_abs_proxy_error_um"] == 20,
          "Repeated-value sensitivity")
    check(a["opposite_beyond_um"] == {"0":7, "5":5, "10":3}, "Exploratory tolerances")
    return x["thicker"], x["thicker"] + a["missing_after"]


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--book", type=Path, help="Original S1 XLSX, unchanged")
    args = cli.parse_args()
    saved = json.loads((HERE/"ahn.json").read_text(encoding="utf-8"))
    low, high = audit(saved)
    if args.book:
        actual = compute(read_original(args.book))
        check(actual == saved, "The source does not reproduce the aggregate file")
        print("Original workbook and aggregate replay passed.")
    else:
        print("Aggregate consistency only. Use --book to replay the original study.")
    print(f"35 paired rows, 7 opposing directions. Thicker with unknown outcomes: {low} to {high} of 44.")


if __name__ == "__main__":
    main()
