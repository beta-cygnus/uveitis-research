"""Verify source receipts and optionally a local copy of the published supplement."""
from argparse import ArgumentParser
from csv import DictReader
from hashlib import sha256
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
PII = "S0014483526004689"
DIGEST = "d84782720baaa2bf343d0d77035a870c77bfb239da82405a366ff5438e28541e"


def need(ok, message):
    if not ok:
        raise ValueError(message)


def main():
    cli = ArgumentParser()
    cli.add_argument("--pdf", type=Path)
    cli.add_argument("--inspect", action="store_true")
    opt = cli.parse_args()
    with (HERE / "sources.csv").open(encoding="utf8", newline="") as f:
        records = list(DictReader(f))
    files = {r["id"]:r for r in records}
    need(len(records) == len(files) == 4, "Receipt count")
    for r in records:
        need(r["time_utc"].startswith("2026-12-30T") and r["status"] == "200"
             and len(r["sha256"]) == 64, "Capture")
    pub = files["publisher"]
    need(PII in files["metadata"]["url"] and
         pub["url"].endswith("1-s2.0-"+PII+"-mmc1.pdf") and pub["format"] == "pdf"
         and pub["sha256"] == DIGEST and pub["bytes"] == "362439", "Publisher PDF")
    need(files["pmc_sd1"]["format"] == "html" and files["nih_xml"]["format"] == "xml",
         "Separate NIH responses")
    print("PASS four saved source receipts. No network requests.")
    if opt.pdf:
        blob = opt.pdf.read_bytes()
        need(blob.startswith(b"%PDF") and sha256(blob).hexdigest() == DIGEST, "PDF version")
        print("PASS local copy matches published supplement")
    if opt.inspect:
        need(opt.pdf, "Add --pdf PATH")
        from pypdf import PdfReader
        pdf = PdfReader(opt.pdf)
        need(len(pdf.pages) == 3 and not list(pdf.attachments), "Page or attachment count")
        pages = [re.sub(r"\s+", "", p.extract_text()).lower() for p in pdf.pages]
        need(all(s in pages[0] for s in ("maryamshayan", "yihechen", "chronicautoimmuneuveitis",
             "supplementaryfigures1", "supplementaryfigures2")), "Article or list")
        need("bodyweight" in pages[1] and "flowcytometry" in pages[1]
             and "lymphoid" in pages[2], "Captions")
        print("PASS three pages, S1 and S2 topics, zero embedded files")


if __name__ == "__main__":
    main()
