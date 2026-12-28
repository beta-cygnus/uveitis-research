"""Reduce the public rabbit workbook to study-specific two-channel tables. Standard library."""
from pathlib import Path
from hashlib import sha256
from decimal import Decimal
from zipfile import ZipFile
from xml.etree import ElementTree as ET
from collections import defaultdict
import re
import argparse
import csv
import io

HERE = Path(__file__).resolve().parent
XLSX = "d281c03f624a72baf9928f7c3efea44148d7c7117f5df7309fc499cc1135f125"
LEVELS = ('0.0001', '0.0003', '0.001', '0.003', '0.01', '0.03', '0.1', '0.3', '1', '3', '10')


def require(condition, message):
    if not condition:
        raise ValueError(message)


def rows(xlsx):
    require(sha256(xlsx.read_bytes()).hexdigest() == XLSX, "Unexpected workbook edition")
    with ZipFile(xlsx) as z:
        strings = [''.join(t.text or '' for t in node.iterfind('.//{*}t'))
                   for node in ET.fromstring(z.read('xl/sharedStrings.xml'))]
        tree = ET.fromstring(z.read('xl/worksheets/sheet1.xml'))
        table = []
        for row in tree.findall('.//{*}row'):
            values = {}
            for cell in row.findall('{*}c'):
                col = cell.attrib['r'].rstrip('0123456789')
                val = cell.findtext('{*}v')
                values[col] = strings[int(val)] if cell.get('t') == 's' else val
            table.append(values)
    require(len(table) == 457, "Unexpected number of workbook rows")
    return [{table[0][c]: v for c, v in row.items()} for row in table[1:]]


def extract(xlsx):
    # Session order and terms of the source loader. Keep the third only for stress tests.
    records = [a for a in rows(xlsx) if a["stimName"] == "SCOTOPIC" and int(a["epNum"]) > 8]
    require(len(records) == 330, "Unexpected eligible row count")
    animals, episodes = [], defaultdict(list)
    blocks = defaultdict(set)
    stored = {}
    for a in records:
        key = a['subjectPIZ']
        require(key != "EE2068", "The loader's string repair should have no matches")
        if key not in animals:
            animals.append(key)
        episode = int(a['epNum'])
        if episode not in episodes[key]:
            episodes[key].append(episode)
        animal = animals.index(key)+1
        block = episodes[key].index(episode)+1
        number = int(re.match(r"Kaninchen([0-9]+)", a['subjectName']).group(1))
        blocks[animal, block].add((int(a["date"]), int(a["dateBorn"]), number))
        intensity = Decimal(a['flashStrength'])
        level = format(round(intensity, 4).normalize(), 'f')
        require(abs(Decimal(level)-intensity) < Decimal('1e-12'), "Unexpected level precision")
        side = a['eyeKey']
        require(side in ('OD', 'OS') and int(a['channel']) == int(side == 'OS'), "Channel conflict")
        require(Decimal(a['backgroundLuminance']) == 0 and Decimal(a['frequency']) == Decimal('0.1'),
                "Unexpected condition")
        mark = animal, block, level, side
        require(mark not in stored, "Duplicate eye and condition")
        amp = 100*Decimal(a['PeakP1Ampl'])
        require(amp > 0 and abs(amp-round(amp)) < Decimal('1e-10'), "Nonpositive or off-grid peak")
        stored[mark] = round(amp), int(a['PeakP1Time'])
    require(len(animals) == 5 and all(v == sorted(v) and len(v) == 3 for v in episodes.values()),
            "Expected five animals with three episodes")
    origin = min(only(blocks[i, 1])[0] for i in range(1, 6))
    output = []
    for i in range(1, 6):
        _, born, name = only(blocks[i, 1])
        require(name == i, "Unexpected initial label")
        for b in (1, 2, 3):
            day, birthday, label = only(blocks[i, b])
            require((birthday != born) == (i == 3 and b == 2), "Date-of-birth conflict changed")
            require(label == (7-i if i in (3, 4) and b == 2 else i), "Name conflict changed")
            for level in LEVELS:
                r, tr = stored[i, b, level, 'OD']
                l, tl = stored[i, b, level, 'OS']
                output.append(dict(rank=i, name_rank=label, block=b, day=day-origin, strength=level,
                                   R_uV_x100=r, L_uV_x100=l, R_ms=tr, L_ms=tl))
    return output


def only(values):
    require(len(values) == 1, "Block metadata conflict")
    return next(iter(values))


def table(rows):
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=list(rows[0]), lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
    return buf.getvalue()


def save(file, text, write):
    target = HERE / file
    if write:
        target.write_text(text, encoding="utf8", newline="\n")
    require(target.read_text(encoding='utf8') == text, "Unexpected " + file)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("xlsx", type=Path, help="Original allDataTestRetest.xlsx")
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    projected = table(extract(args.xlsx))
    save("pairs.csv", projected, args.write)
    print("Verified 330 positive scotopic amplitudes, digest", sha256(projected.encode()).hexdigest())
