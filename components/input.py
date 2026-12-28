"""Reduce six plotted components to sufficient totals and feasible unilateral subtotals."""
from pathlib import Path
from hashlib import sha256
import csv
import io
import argparse
import sys
from typing import NamedTuple

HERE = Path(__file__).resolve().parent


def check(ok, note):
    if not ok:
        raise ValueError(note)


class Visit(NamedTuple):
    mouse: str
    week: int
    three: int
    upper: int
    structure: int
    vitreous: int
    layer: int

    def scores(self):
        a = self.three + self.vitreous
        b = a + self.layer
        return dict(total=b + self.structure, omit_S=b, omit_SR=a, vitreous=self.vitreous)


def projection(charts):
    out = []
    for i in range(78):
        three = [charts[k][i] for k in ("A2a", "A2b", "A2c")]
        x = Visit("M" + str(i // 13 + 1), i % 13, sum(three), sum(min(4, a) for a in three),
                  charts["A2d"][i], charts["A3a"][i], charts["A3b"][i])
        check(x.scores()["total"] == charts["A3c"][i], "Six-component checksum")
        out.append(x)
    return out


def render(visits):
    s = io.StringIO()
    w = csv.writer(s, lineterminator="\n")
    w.writerow(Visit._fields)
    w.writerows(visits)
    return s.getvalue()


def load():
    values = (HERE / "projection.csv").read_text(encoding="utf8")
    lines = csv.reader(io.StringIO(values))
    check(tuple(next(lines)) == Visit._fields, "Column order")
    visits = [Visit(mouse, *map(int, rest)) for mouse, *rest in lines]
    check([(r.mouse, r.week) for r in visits] ==
          [("M" + str(m), t) for m in range(1, 7) for t in range(13)], "Roster")
    for x in visits:
        check(0 <= x.three-x.upper <= x.upper <= min(x.three, 12), "Invalid attainable interval")
    source = HERE.parent / "theses" / "checks.csv"
    ref = {r["panel"]: r["sha256"] for r in csv.DictReader(source.read_text().splitlines())}
    columns = {"A3a": [v.vitreous for v in visits], "A2d": [v.structure for v in visits],
               "A3b": [v.layer for v in visits], "A3c": [v.scores()["total"] for v in visits]}
    for k, array in columns.items():
        check(sha256(bytes(array)).hexdigest() == ref[k], "Unexpected curve " + k)
    check(sha256(values.encode()).hexdigest() == "47974f2122784e03ea1c337942685c42a392bcdfc3da14e1c3a54ad606b79b75", "Projected input changed")
    return [visits[13*j+1:13*(j+1)] for j in range(6)]


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--pdf", type=Path, help="optional original thesis PDF")
    cli.add_argument("--write", action="store_true")
    args = cli.parse_args()
    if args.pdf:
        sys.path.insert(0, str(HERE.parent / "theses"))
        import vectors
        recorded = {r["panel"]: r for r in vectors.rows(vectors.HERE / "checks.csv")}
        charts = vectors.verify_pdf(args.pdf.read_bytes(), recorded)
        table = render(projection(charts))
        if args.write:
            (HERE / "projection.csv").write_text(table, encoding="utf8", newline="\n")
        check((HERE / "projection.csv").read_text(encoding="utf8") == table, "Source projection changed")
    elif args.write:
        cli.error("--write requires the original PDF")
    print("Reconciled the 6-component totals and primary panels for", len(load()), "mice")
