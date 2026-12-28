"""Reconcile the six published trajectories with chart markers in Shome's thesis.

Run with no arguments for a fingerprint check. With --pdf, additionally re-read
the original University of Auckland PDF from disk using the optional pypdf.
No download, raster extraction or writes.
"""
import argparse
import csv
import io
from collections import defaultdict
from hashlib import sha256
from pathlib import Path

HERE = Path(__file__).resolve().parent
PDF_SHA = "b5d3c275d29aa470f6364e8e4c0ec5ac5dc16046e7a5dfec23ae7d5992845d4d"
# Chart object names and their positions in this PDF only.
LOCATIONS = {
    142: {857: "A2d", 858: "A2b", 859: "A2c", 860: "A2a"},
    143: {863: "A3a", 864: "A3b", 865: "A3c"},
}
# (stroke colour, path operations, x/y offsets from the centre to the
# first drawing coordinate). Order in the two legends, M1 through M6.
MARKERS = [
    ((1, 0, 0), 5, 18, 0),
    ((0, 0, 1), 1, -18, -18),
    ((0.0196, 0.745, 0.471), 3, 0, 18),
    ((0,), 3, -18, 18),
    ((0.678, 0.0275, 0.89), 4, 0, 18),
    ((1, 0, 0), 10, 0, 22.5),
]
TARGET = {"A2d": 4, "A3a": 1, "A3b": 10}


def check(ok, detail):
    if not ok:
        raise ValueError(detail)


def rows(path):
    with path.open(encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def digest(values):
    check(len(values) == 78, "six mice x thirteen observations required")
    return sha256(bytes(values)).hexdigest()


def reconcile(source, record):
    paths = {}
    for r in rows(source / "paths.csv"):
        key = (r["panel"], r["mouse"], r["path"])
        check(key not in paths, "duplicate trajectory")
        paths[key] = [int(r[f"w{i}"]) for i in range(13)]
    readings = rows(source / "readings.csv")
    for panel, expected in TARGET.items():
        candidates = [r for r in readings if r["panel"] == panel]
        check(len(candidates) == int(record[panel]["candidates"]), "candidate count")
        hits = []
        for r in candidates:
            keys = r["paths"].split("|")
            values = [v for m, k in enumerate(keys, 1) for v in paths[panel, f"M{m}", k]]
            match = digest(values) == record[panel]["sha256"]
            check(match == (r["nominated"] == "1"), "nomination mismatch")
            if match:
                hits.append(int(r["reading"]))
        check(hits == [expected], panel + " reading mismatch")
        print(f"{panel}  78 values, only reading {expected} of {len(candidates)} matches")


def chart(operations, panel):
    """Parse stroke geometry in local chart units, before page placement."""
    axes, path, points = [], [], defaultdict(list)
    colour = None
    for op, args in operations:
        if op in ("G", "RG"):
            colour = tuple(args)
        if op in ("m", "l", "c", "re"):
            path.append(args[:2])
        if op in ("f", "f*", "S", "s", "B", "B*", "n"):
            if len(axes) < 2:
                axes.append(path)
            if op == "S":
                points[colour, len(path)].append(path[0])
            path = []

    def limits(axis, dim):
        # Skip the axis bar, then use the centre of each end tick.
        return [(axis[j][dim] + axis[j+3][dim])/2 for j in (4, -4)]

    x0, x1 = limits(axes[0], 0)
    y0, y1 = limits(axes[1], 1)
    check((x1-x0, y1-y0) == (1350, 900), "chart geometry")
    top = 45 if panel == "A3c" else 8
    values, legend = [], []
    errors = [0, 0]
    for colour, n, dx, dy in MARKERS:
        pts = sorted(points[colour, n])
        check(len(pts) == 14 and pts[-1][0] > x1, panel + " legend")
        legend.append(pts[-1][1]-dy)
        for w, (x, y) in enumerate(pts[:-1]):
            week = (x-dx-x0)*12/(x1-x0)
            grade = (y-dy-y0)*top/(y1-y0)
            errors[0] = max(errors[0], abs(week-w))
            errors[1] = max(errors[1], abs(grade-round(grade)))
            check(0 <= round(grade) <= top and max(errors) < .03, panel + " off grid")
            values.append(round(grade))
    check(all(a > b for a, b in zip(legend, legend[1:])), panel + " legend order")
    return values, errors


def verify_pdf(data, record):
    check(sha256(data).hexdigest() == PDF_SHA, "expected the original thesis PDF")
    from pypdf import PdfReader
    from pypdf.generic import ContentStream
    doc = PdfReader(io.BytesIO(data))
    results = {}
    for page, names in LOCATIONS.items():
        objects = doc.pages[page-1]["/Resources"]["/XObject"]
        check(len(objects) == 1, "chart container")
        obj = next(iter(objects.values())).get_object()
        charts = obj["/Resources"]["/XObject"]
        for number, panel in names.items():
            stream = charts[f"/Meta{number}"]
            operations = ((op.decode(), [float(x) for x in args])
                          for args, op in ContentStream(stream, doc).operations
                          if op in b"G RG m l c re f f* S s B B* n".split())
            values, err = chart(operations, panel)
            check(digest(values) == record[panel]["sha256"], panel + " hash")
            check(sum(values) == int(record[panel]["sum"]), panel + " sum")
            results[panel] = values
            print(f"{panel}  78 marks, max offset {err[0]:.5f} week, {err[1]:.5f} point")
    total = results.pop("A3c")
    check([sum(x) for x in zip(*results.values())] == total, "total mismatch")
    check(total[12::13] == [42, 41, 42, 41, 44, 36], "terminal markers")
    print("PDF  546 markers, 78/78 component sums agree with the drawn total")
    return {**results, "A3c": total}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=HERE.parent / "source")
    parser.add_argument("--pdf", type=Path, help="optional local copy of Shome (2023)")
    args = parser.parse_args()
    record = {r["panel"]: r for r in rows(HERE / "checks.csv")}
    if args.pdf:
        verify_pdf(args.pdf.read_bytes(), record)
    reconcile(args.source, record)


if __name__ == "__main__":
    main()
