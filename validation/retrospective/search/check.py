"""Verify search counts offline, optionally against the original files."""
import argparse
import csv
import hashlib
import json
import re
from collections import Counter
from pathlib import Path
from urllib.parse import urlparse

HERE = Path(__file__).resolve().parent


def read(stem):
    with (HERE / (stem + ".csv")).open(encoding="utf8", newline="") as fh:
        return list(csv.DictReader(fh))


def need(condition, msg):
    if not condition:
        raise ValueError(msg)


def verify_file(item, root, name):
    need(Path(name).name == name and name not in ("", ".", ".."), "unsafe name")
    need(re.fullmatch("[a-f0-9]{64}", item["sha256"]) and int(item["bytes"]) > 0, name)
    if root is None:
        return
    data = (root / name).read_bytes()
    need(len(data) == int(item["bytes"]) and hashlib.sha256(data).hexdigest() == item["sha256"], name)
    return data


def check(originals=None):
    queries, candidates, receipts = map(read, ("queries", "candidates", "receipts"))
    keyed = {c["id"]: c for c in candidates}
    need(len(keyed) == len(candidates) == 213, "ID count")
    need(sum(k.startswith("PMC") for k in keyed) == 212, "article count")
    need([(r["set"], int(r["hits"])) for r in queries] ==
         [("primate", 42), ("eye", 108), ("mouse", 45), ("other", 20)], "hit counts")
    valid = {q["set"] for q in queries}
    for key, row in keyed.items():
        tags = row["sets"].split()
        need(re.fullmatch("(?:PMC|PPR)[0-9]+", key) and tags and
             set(tags) <= valid and len(tags) == len(set(tags)), key)
    need({k for k, v in keyed.items() if " " in v["sets"]} ==
         {"PMC7846953", "PPR1059640"}, "duplicate hits")
    for query in queries:
        label = query["set"]
        ids = [k for k, c in keyed.items() if label in c["sets"].split()]
        need(len(ids) == int(query["hits"]) and
             sum(k.startswith("PMC") for k in ids) == int(query["with_pmcid"]), label)
        raw = verify_file(query, originals, label + "-trial.json")
        if raw:
            payload = json.loads(raw)
            hits = payload["resultList"]["result"]
            need(len(hits) == len(ids) == payload["hitCount"], label)
            expected = {x.get("pmcid", x["id"]): x.get("doi", "") for x in hits}
            need(expected == {k: keyed[k]["doi"] for k in ids}, label)
    need(Counter(r["kind"] for r in receipts) ==
         {"article": 36, "supplement": 5, "regulatory": 4}, "source counts")
    articles = {r["id"]: r["doi"] for r in receipts if r["kind"] == "article"}
    need(len(articles) == 36 and len(articles.keys() & keyed.keys()) == 30, "overlap")
    need(len({r["file"] for r in receipts}) == len(receipts), "filenames")
    for key, c in keyed.items():
        need(c["xml_here"] == str(int(key in articles)), key)
        if key in articles:
            need(c["doi"].lower() == articles[key].lower(), key)
    for item in receipts:
        url = urlparse(item["source"])
        need(url.scheme == "https" and url.netloc in
             {"pmc-oa-opendata.s3.amazonaws.com", "www.accessdata.fda.gov"}, "source")
        if item["kind"] == "supplement":
            need(item["id"] in articles, "parent article")
        verify_file(item, originals, item["file"])
    print("PASS 215 hits, 213 identifiers, 212 PMC. 30 selected XML plus 6 other XML.")
    print("Verified 49 original files." if originals else "Offline metadata only.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--originals", type=Path)
    check(parser.parse_args().originals)
