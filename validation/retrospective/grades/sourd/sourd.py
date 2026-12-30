"""Recheck the Sourd et al. NHP endpoint transcription and regenerate comparisons."""
import argparse
import csv
import hashlib
import io
import json
import re
from collections import defaultdict
from fractions import Fraction as F
from itertools import combinations, product
from pathlib import Path
from xml.etree import ElementTree as ET

HERE = Path(__file__).resolve().parent
EYES = ("1R", "1L", "2R", "2L")
ERG_WEEKS = (0, 10)  # weeks shown on S3 and S4
BOTH = ("DA3", "DA10", "LA3")
SIGNALS = ("DA0.01", *BOTH[:2], "OP", "LA3", "LA30")
KEYS = ("a_ms", "a_uv", "response_ms", "response_uv")
RECORDS = "b5e388b9f4053e598a6bfd0a4cdea12f4504acdfe6103d7a59fe67429edd5c35"
PDF = "02e7e915eb12bf2965b040323ec61374432bc5c76904fc87067d9fdb0fcfa78e"
XML = "ba3bc09d94d2c3293d6102f6e2d066d95c7b5a462f0081f34d03074739f98fd0"
FIGURE = "9a325bdd7137d1d2645f6bef821b830e0c9cbeb4a70793eda7d183b6e93e1925"


def require(test, message):
    if not test:
        raise ValueError(message)


def checked(path, digest, normalize=False):
    data = path.read_bytes()
    if normalize:
        data = data.replace(b"\r\n", b"\n")
    require(hashlib.sha256(data).hexdigest() == digest, f"Unexpected file {path}")
    return data


def field(s):
    require(re.fullmatch(r"-?[0-9]+(?:\.[0-9]+)?", s), "Invalid number")
    return F(s), F(1, 2 * 10**len(s.partition(".")[2]))


def read():
    data = checked(HERE / "records.csv", RECORDS, True)
    blocks = defaultdict(dict)
    for row in csv.DictReader(io.StringIO(data.decode())):
        key = row["animal"] + row["eye"], row["signal"], int(row["week"])
        require(row["row"] not in blocks[key], f"Duplicated record in {key}")
        fields = {k: field(row[k]) for k in KEYS if row[k]}
        expected = KEYS if key[1] in BOTH else KEYS[2:]
        require(tuple(fields) == expected, f"Unexpected fields in {key}")
        for k, (center, radius) in fields.items():
            require(center < -radius if k == "a_uv" else center > radius, f"Sign error {key}")
        blocks[key][row["row"]] = fields
    require(set(blocks) == set(product(EYES, SIGNALS, ERG_WEEKS)), "Incomplete grid")
    checked_counts = 0
    for (eye, signal, week), block in blocks.items():
        count = 3 if (eye, signal) == ("1L", "DA0.01") else 2
        require(set(block) == {"summary", *(str(i + 1) for i in range(count))}, "Repeat mismatch")
        for k, (x, r) in block["summary"].items():
            pairs = [fields[k] for num, fields in block.items() if num != "summary"]
            center, radius = (sum(col) / count for col in zip(*pairs))
            require(abs(center - x) <= radius + r, f"Check summary {eye} {signal} {week} {k}")
            checked_counts += 1
    require(checked_counts == 144, "Unexpected summary count")
    return blocks


def value(rec, component):
    if component == "A":
        a, radius = rec["a_uv"]
        return -a, radius
    if component == "P":
        a, ra = rec["a_uv"]
        b, rb = rec["response_uv"]
        return b + a, ra + rb
    return rec[component]


def endpoint(block, component):
    x, _ = value(block["summary"], component)
    rows = [value(rec, component) for n, rec in block.items() if n != "summary"]
    lo, hi = min(y - r for y, r in rows), max(y + r for y, r in rows)
    require(0 < lo <= hi, "Positive interval required for gain calculations")
    return x, lo, hi


def pretty(q, places=2):
    return f"{float(q):.{places}f}".rstrip("0").rstrip(".") or "0"


def comparisons(blocks):
    out = io.StringIO()
    writer = csv.writer(out, lineterminator="\n")
    writer.writerow(("eye", "signal", "component", "unit", "summary_baseline", "summary_week10",
                     "difference", "pct_change", "baseline_low", "baseline_high", "week10_low",
                     "week10_high", "difference_low", "difference_high", "direction"))
    peaks = defaultdict(dict)
    for eye, signal in product(EYES, SIGNALS):
        parts = ["response_uv", "response_ms"]
        if signal in BOTH:
            parts = ["A", "response_uv", "P", "a_ms", "response_ms"]
        for comp in parts:
            x, a, b = endpoint(blocks[eye, signal, 0], comp)
            y, c, d = endpoint(blocks[eye, signal, 10], comp)
            lo, hi = c - b, d - a
            direction = "up" if lo > 0 else "down" if hi < 0 else "unresolved"
            is_time = comp.endswith("ms")
            name = {"response_uv": "OP sum" if signal == "OP" else
                    "flicker" if signal == "LA30" else "b"}.get(comp, comp)
            writer.writerow([eye, signal, name, "ms" if is_time else "uV", pretty(x), pretty(y),
                             pretty(y - x), "" if is_time else pretty(100 * (y / x - 1)),
                             *(pretty(t) for t in (a, b, c, d, lo, hi)), direction])
            if comp == "P":
                peaks[eye][signal] = (a, b, c, d)
    return out.getvalue(), peaks


def shared(terms):
    # Each (a,b,c,d) is [a,b] at baseline and [c,d] at week 10.
    lo = max(a / d for a, b, c, d in terms)
    hi = min(b / c for a, b, c, d in terms)
    # Post hoc sensitivity. With t=h/(1+h), these lines bound the smallest
    # extra symmetric additive discrepancy per date, in measured P units.
    lines = [(F(0), F(0))]
    for a, b, c, d in terms:
        lines.extend([(a, -a - d), (-b, b + c)])
    candidates = {F(0), F(1)}
    for (x, m), (y, n) in combinations(lines, 2):
        if m != n:
            t = (x - y) / (n - m)
            if 0 < t < 1:
                candidates.add(t)
    err = min(max(x + t * m for x, m in lines) for t in candidates)
    require((err == 0) == (lo <= hi), "Threshold discrepancy")
    require(err < min(min(a, c) for a, b, c, d in terms), "Check positivity")
    # At this error, inflated intervals must overlap.
    require(max((a - err)/(d + err) for a, b, c, d in terms) <=
            min((b + err)/(c - err) for a, b, c, d in terms), "Unattainable threshold")
    return {"lower": str(lo), "upper": str(hi), "overlap": lo <= hi, "extra_uv": str(err)}


def gains(peaks):
    return {eye: {"+".join(keys): shared([peaks[eye][k] for k in keys])
                  for keys in (("DA3",), ("DA10",), ("LA3",), BOTH[:2], BOTH)}
            for eye in EYES}


# Hand-labelled OCT strip positions, following the printed S1/S2 rows.
WEEKS = tuple(range(0, 13, 2))
MONTAGES = (
    (3, 410, 333, (598, 765, 1320, 1520, 2252, 2440, 2960, 3123),
     ("1R.1", "1R.2", "1L.3", "1L.4", "2R.1", "2R.2", "2L.3", "2L.4")),
    (5, 266, 330, (667, 1245, 2019, 2610), EYES)
)


def coverage():
    lines = ["page,track," + ",".join(f"week{w}" for w in WEEKS) + ",both_erg_dates"]
    for page, _, _, _, tracks in MONTAGES:
        for track in tracks:
            flags = [int(track != "2L.3" or week >= 6) for week in WEEKS]
            lines.append(",".join(map(str, (page, track, *flags, flags[0] * flags[5]))))
    return "\n".join(lines) + "\n"


def check_source(directory, blocks, pixels):
    pdf = checked(directory / "mmc1.pdf", PDF)
    xml = checked(directory / "PMC13148909.1.xml", XML)
    checked(directory / "gr2.jpg", FIGURE)
    study = ET.fromstring(xml)

    def body(node):
        return " ".join("".join(node.itertext()).split())

    require("10.1016/j.omta.2026.201726" in body(study.find(".//article-meta")), "DOI mismatch")
    text = body(study.find("body"))
    require("No clinical signs of media opacity" in text, "Visibility statement missing")
    require("outer retinal and RPE atrophy by 12 weeks" in text, "Timing not confirmed")
    require("left eye inferior arcade of NHP2" in body(study.find(".//fig[@id='fig2']")),
            "Localization not confirmed")
    paragraph, = [body(p) for p in study.iterfind(".//body//p")
                  if body(p).startswith("Light and dark-adapted ERGs were also obtained")]
    require("baseline and 10 weeks" in paragraph, "ERG dates missing")
    pairs = re.findall(r"(\d+(?:\.\d+)?) to (\d+(?:\.\d+)?) μV.*?(right|left) eye", paragraph)
    expected = []
    for animal, response in (("1", "DA0.01"), ("2", "LA30"), ("2", "LA3")):
        for eye, side in (("R", "right"), ("L", "left")):
            numbers = [pretty(blocks[animal + eye, response, week]["summary"]["response_uv"][0])
                       for week in (0, 10)]
            expected.append((*numbers, side))
    require(pairs == expected, "ERG summaries disagree with published text")
    print("Source digests, eye and timing text, 12 published summary numbers agree")
    if not pixels:
        return
    from pypdf import PdfReader  # optional, with Pillow
    reader = PdfReader(io.BytesIO(pdf))
    for animal in (1, 2):
        caption = " ".join(reader.pages[5 + 2 * animal].extract_text().split())
        require(f"Electroretinogram of NHP{animal}." in caption and
                "baseline and 10 weeks" in caption, f"S{2+animal} caption changed")
    for page, x0, dx, centers, tracks in MONTAGES:
        im = reader.pages[page - 1].images[0].image.convert("L")
        for track, y in zip(tracks, centers):
            for col, week in enumerate(WEEKS):
                x = x0 + col * dx
                count = sum(im.getpixel((x + i, y + j)) < 130
                            for i in range(-110, 111, 10) for j in range(-42, 43, 6))
                expected_panel = track != "2L.3" or week >= 6
                require(count > 200 if expected_panel else count < 10,
                        f"Manually recheck page {page} {track} week {week}")
    print("S3/S4 dates and 84 S1/S2 strip positions agree with the inventory")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--write", action="store_true", help="regenerate the local comparison files")
    ap.add_argument("--source", type=Path, help="directory with the three source files")
    ap.add_argument("--pixels", action="store_true", help="also check PDF layout with pypdf and Pillow")
    args = ap.parse_args()
    if args.pixels and not args.source:
        ap.error("--pixels requires --source")
    blocks = read()
    changes, peaks = comparisons(blocks)
    results = gains(peaks)
    files = {"changes.csv": changes, "coverage.csv": coverage(),
             "gains.json": json.dumps(results, indent=2) + "\n"}
    for name, data in files.items():
        path = HERE / name
        if args.write:
            path.write_bytes(data.encode())
        require(path.read_text(encoding="utf-8") == data, f"Mismatch in {name}")
    print("48 panels, 98 numbered rows, 48 summaries, 144 summary fields and 84 comparisons checked")
    for eye in EYES:
        print(eye, "minimum extra P error in uV (two dark, then all three)",
              *(pretty(F(results[eye][mode]["extra_uv"]), 4)
                for mode in ("DA3+DA10", "DA3+DA10+LA3")))
    if args.source:
        check_source(args.source, blocks, args.pixels)


if __name__ == "__main__":
    main()
