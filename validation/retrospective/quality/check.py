"""Check target-specific assessability in published MUST aggregate tables."""
from argparse import ArgumentParser
from csv import DictReader
from hashlib import sha256
from io import BytesIO
from pathlib import Path
from xml.etree import ElementTree as ET
from zipfile import ZipFile


def need(ok, message):
    if not ok:
        raise ValueError(message)


def text(node):
    return " ".join("".join(node.itertext()).split())


def verify_sources(folder):
    def source(row):
        file = folder / row["url"].split("/")[-1]
        blob = file.read_bytes()
        need(sha256(blob).hexdigest() == row["sha256"], row["id"])
        if row["format"] == "docx":
            with ZipFile(BytesIO(blob)) as doc:
                blob = doc.read("word/document.xml")
        return ET.fromstring(blob)

    with Path(__file__).with_name("sources.csv").open(encoding="utf8", newline="") as f:
        docs = {r["id"]:source(r) for r in DictReader(f)}
    photos = text(docs["PMC5017967"].find(".//sec[@id='Sec13']"))
    need(all(s in photos for s in ("479 eyes", "437 eyes", "53 eyes (12 %)", "154 of",
         "101 eyes", "53 eyes", "283 eyes", "384 eyes")), "Color denominators")
    need("Cannot Grade is assigned" in text(docs["must_form"]), "Grading manual")
    repeat = text(docs["PMC3824621"].find(".//table-wrap[@id='T3']"))
    need(all(s in repeat for s in ("n= 78", "Quality Score69", "Cystoid spaces64",
         "Epiretinal membrane61")), "Regrade sample")
    paired = docs["PMC3758459"].findall(".//table-wrap[@id='T1']//tr")[3:8]
    values = [[text(e).split(" ")[0] for e in r if e.tag == "td"] for r in paired]
    need([(r[1], r[-1]) for r in values] ==
         [("167","3"), ("54",""), ("142","3"), ("54","26"), ("19","11")], "Modalities")
    follow = text(docs["PMC3223264"].find(".//sec[@id='S12']"))
    need(all(s in follow for s in ("126 eyes", "128 eyes", "75 eyes", "N = 9", "N = 4",
         "N = 3", "N = 1", "N = 36")), "Follow-up sample")
    quality = text(docs["PMC4910817"].find(".//table-wrap[@id='T3']"))
    need("Disc Center Quality66%" in quality and "Disc Temporal Quality81%" in quality,
         "Field quality")
    print("PASS five journal reports and the grading manual")


def main():
    ap = ArgumentParser()
    ap.add_argument("--sources", type=Path, help="Folder of the original files listed in sources.csv")
    args = ap.parse_args()
    imaged, all_lost, target_lost = 437, 53, 154
    usable = imaged-all_lost
    other = target_lost-all_lost
    need(usable == 384 and imaged-target_lost == 283 and target_lost == 101+53, "Color")
    print("Photos with some readable features but no edema grade", other, "/", usable)
    n, quality_agreement = 78, 69
    for name, feature_agreement, expected in (("Cystoid spaces",64,(5,14)), ("Membrane",61,(8,17))):
        # Cells are agreement on both, quality only, feature only and neither.
        cells = [(quality_agreement-j, j, feature_agreement-quality_agreement+j, n-feature_agreement-j)
                 for j in range(n+1)]
        allowed = [r[1] for r in cells if min(r) >= 0]
        need(allowed == list(range(expected[0], expected[1]+1)), name)
        print(name, "quality agrees while feature differs", expected)
    cross = ((167+54+142, 3+3), (54,26), (19,11))
    need(tuple(map(sum,cross)) == (369,80,30) and tuple(map(sum,zip(*cross))) == (436,43),
         "FA vs OCT")
    print("OCT thickness available, FA unassessable", cross[1][0], "/", sum(cross[1]))
    need(75+9+4+3+1+36 == 128 and 126+194 != 322, "Six-month denominators")
    print("Incomplete six-month follow-up", 128-75, "including", 3+36, "OCT quality exclusions")
    if args.sources:
        verify_sources(args.sources)


if __name__ == "__main__":
    main()
