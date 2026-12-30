"""Independent aggregate constraint from Knickelbein et al., Tables 2 and 3."""
import argparse
from decimal import Decimal as D
from hashlib import sha256
from pathlib import Path
from xml.etree import ElementTree as ET

# Published numbers, in thousandths of a base-10 log unit, a then b.
RC = {("T2", 3): (300, 216), ("T2", 30): (198, 150),
      ("T3", 3): (200, 106), ("T3", 30): (75, 79)}
SHA = "25d693572decb0835be13c1bde1e753ed6889066dedd4cbfa43a091b7ed92e09"


def require(test):
    if not test:
        raise ValueError("Unexpected birdshot source or lower-bound result")


def source(file):
    require(sha256(file.read_bytes()).hexdigest() == SHA)
    root = ET.parse(file)
    for (table, flash), expected in RC.items():
        rows = root.findall(f".//table-wrap[@id='{table}']//tr")
        cells = [["".join(c.itertext()).strip() for c in row] for row in rows]
        for wave, value in zip("ab", expected):
            found = [r[1] for r in cells if r[0] == f"DA{flash} {wave}-wave"]
            require(len(found) == 1 and D(found[0].split()[0])*1000 == value)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--xml", type=Path)
    args = parser.parse_args()
    if args.xml:
        source(args.xml)
    for (table, flash), (a, b) in RC.items():
        # Two RCs, each within 0.0005. Equation 1 uses 1.96 times RMS.
        exponent = D(abs(a-b)-1)/1960
        factor = D(10)**exponent
        e = (factor-1)/(factor+1)
        require(abs((1+e)/(1-e)-factor) < D("1e-24") and 0 < e < 1)
        print(table, f"DA{flash}", f"RMS gap >= {exponent:.7f} log",
              f"factor {factor:.7f}", f"required per-visit fraction {100*e:.5f}%")
    print("PASS rounded lower bounds. No microvolt or clinical threshold inferred.")


if __name__ == "__main__":
    main()
