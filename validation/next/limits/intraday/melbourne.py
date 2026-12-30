"""Read the control measurements in memory from Tran et al. v2, CC BY 4.0.

Only inspect the pinned public workbooks. Numerical results in repeat.py.
"""
import re
from fractions import Fraction as Q
from hashlib import sha256
from pathlib import Path
from xml.etree import ElementTree as ET
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
V2 = "a2505269f8f57f5752e854d60dfe295feb2e993e913df4b582200899e196e530"
V1 = "0dfc314cf738c30cc587715bb48a9efa245643fafa9cd41bc18a852bfdb0dc88"


def require(test):
    if not test:
        raise ValueError("Unexpected study input or failed check")


def read(book, digest):
    require(sha256(book.read_bytes()).hexdigest() == digest)
    with ZipFile(book) as z:
        def xml(name):
            return ET.fromstring(z.read("xl/" + name + ".xml"))
        names = [n.get("name") for n in xml("workbook").findall(".//{*}sheet")]
        strings = ["".join(c.itertext()) for c in xml("sharedStrings").findall("{*}si")]

        def sheet(i, name):
            require(names[i - 1] == "Ctrl " + name + " Data")
            table = {}
            for c in xml(f"worksheets/sheet{i}").findall(".//{*}c"):
                v = c.findtext("{*}v")
                if v is not None:
                    table[c.get("r")] = strings[int(v)] if c.get("t") == "s" else v
            return table
        return sheet(1, "Demographic"), sheet(7, "ERG"), sheet(9, "OCT")


def keys(table, first, size, side="B"):
    ids = {}
    require(table[f"A{first-1}"] == "Px ID")
    for i in range(first, first+size):
        name = table[f"A{i}"].replace(" ", "")
        eye = table[f"{side}{i}"]
        require(eye in {"RE", "LE"} and re.fullmatch(r"ID[0-9]{3}", name))
        require(name not in ids)
        ids[name] = eye, str(i)
    require(f"A{first+size}" not in table)
    return {(name, eye): row for name, (eye, row) in ids.items()}


def control(source):
    demo, e, o = source
    dk, ek, ok = keys(demo, 3, 21, "D"), keys(e, 2, 17), keys(o, 2, 15)
    require(ek.keys() | ok.keys() <= dk.keys())
    require(len(ek.keys() & ok.keys()) == 13 and sum(k[1] == "RE" for k in ek) == 10)
    require(len(e) == 18*14 and len(o) == 16*20)
    for cols, t in (("DFH", "before"), ("JLN", "after")):
        for c, label in zip(cols, ["a-wave", "b-wave", "Flicker"]):
            require(e[c+"1"] == f"{label} amplitude {t} (uV)")
    for cols, t in (("IK", "before"), ("RT", "after")):
        for c, label in zip(cols, ["ONL", "TRT"]):
            require(o[c+"1"] == f"{label} {t} (µm)")
    rows = []
    for key, i in ek.items():
        cells = [e[c+i] for c in "DFHJLN"]
        vals = [float(value) for value in cells]
        require(all(abs(Q(c)-Q(f"{v:.1f}")) <= Q(6, 10**15) for c, v in zip(cells, vals)))
        for m, v in enumerate(vals):
            require(round(v, 1) == v and (v < 0 if m % 3 == 0 else v > 0))
        for c, f in ("CE", "IK"):
            require(0 < float(e[c+i]) < float(e[f+i]))
        diff = ["", ""]
        if key in ok:
            j = ok[key]
            diff = [f"{float(o[v+j])-float(o[u+j]):.6f}" for u, v in ["IR", "KT"]]
        rows.append([f"{abs(v):.1f}" for v in vals] + diff)
    require(len({tuple(r[:6]) for r in rows}) == 17)
    return rows
