"""Check every aggregate displayed in the Kiel page against the separate audits."""
import json
import math
from pathlib import Path
import re
import behavior
import contrast

html = (Path(__file__).resolve().parents[3] / "Review.html").read_text(encoding="utf8")


def extract(name):
    value, = re.findall(r"^const " + name + r"=(\{.*\});$", html, re.M)
    return json.loads(value)


def validate():
    y = {str(d): {lab: [float(x)/1000 for x in vals]
                  for (t, lab), vals in behavior.EXPECTED.items() if t == ref}
         for d, ref in [(10, 2), (13, 3)]}
    z = {str(d)+str(int(ordered))+str(int(floor)):
         [x/1000 if math.isfinite(x) else None for x in vals[:4]] + [vals[-1]]
         for (d, ordered, floor), vals in contrast.EXPECTED.items()}
    if extract("acuity") != y or extract("contrastBands") != z:
        raise ValueError("Kiel panel no longer matches the frozen calculations")
    if any(not (-0.32 < x < 0.32) for group in y.values() for vals in group.values() for x in vals):
        raise ValueError("Acuity bounds extend outside the plotted scale")
    print("PASS 32 acuity endpoints and 8 contrast scenarios checked against frozen aggregates")


if __name__ == "__main__":
    validate()
