"""Offline source-register integrity check. Does not fetch papers or certify their contents."""
from argparse import ArgumentParser
from collections import Counter
import csv
from pathlib import Path
import re
from urllib.parse import unquote, urlsplit


HEADER = ("study_id study source_url project_note species unit subject_key eye_key time_key "
          "inflammation structural_injury independent_visibility absolute_repeat_erg recording_quality "
          "direct_q1 direct_q2 direct_q3 component_help verification_limit independence next_recheck").split()
QUESTIONS = ("direct_q1", "direct_q2", "direct_q3")
LABELS = ("yes", "no", "unresolved", "outside")
# A new 'yes' merits an explicit source review. Add (study_id, direct_qN) after that review.
CONFIRMED = set()
# Sentinel identifiers guard key decisions without freezing the size of the register.
TARGETS = {
    "shome_2023": "10.3390/biomedicines11072022",
    "shome_thesis": "hdl.handle.net/2292/68877",
    "bristol_tx": "10.5523/bris.ypfrg4sz8jwi2ehjqjubbq526",
    "bristol_confocal": "10.5523/bris.1hvd8aw0g6l6g28fnub18hgse4",
    "chen_imaging": "10.1371/journal.pone.0063904",
    "shayan_2026": "10.1016/j.exer.2026.111312",
    "harvard_ize4oa": "10.7910/dvn/ize4oa",
    "crabtree_dryad": "10.5061/dryad.q83bk3jkq",
    "maples_reread": "10.6084/m9.figshare.24328660.v3",
    "unno_paired": "10.6084/m9.figshare.21694847.v1",
    "rabbit_bach": "10.6084/m9.figshare.4246982.v1",
}
# Published article and repository links used instead of DOI links in the local notes.
ALIASES = {
    "academic.oup.com/discovimmunology/article/5/1/kyaf019/8362501": "10.1093/discim/kyaf019",
    "pmc.ncbi.nlm.nih.gov/articles/pmc8314642": "10.1186/s13287-021-02395-6",
    "pmc.ncbi.nlm.nih.gov/articles/pmc13226665": "10.1038/s41598-026-54450-y",
}


def require(ok, why):
    if not ok:
        raise ValueError(why)


def identity(url):
    u = urlsplit(url)
    require(u.scheme == "https" and u.hostname and "." in u.hostname and
            u.netloc == u.hostname and not re.search(r"[\s\\]", url), "Invalid source URL")
    # The article identifier can occur in a publisher path or a PLOS query.
    value = unquote(u.netloc + u.path + ("?" + u.query if u.query else "")).casefold().rstrip("/")
    if value.startswith("data.bris.ac.uk/data/dataset/"):
        return "10.5523/bris." + value.rsplit("/", 1)[1]
    doi = re.search(r"(?:/|=)(10\.[0-9]{4,9}/[^?&\s]+?)(?:/full)?$", value)
    if doi:
        return doi.group(1)
    return ALIASES.get(value, value)


def note(base, rel):
    require(re.fullmatch(r"(?:\.\./)?[\w./-]+\.md", rel), "Expected a relative Markdown note")
    target = (base / rel).resolve()
    require(target.is_relative_to(base.parent) and target.is_file(), f"Missing or unsafe note: {rel}")
    return target.read_text(encoding="utf-8-sig")


def check(base, records):
    ids, sources, confirmed = {}, set(), set()
    counts = {q: Counter() for q in QUESTIONS}
    for line, row in enumerate(records, 2):
        require(len(row) == len(HEADER) and all(v and v.strip() == v and v.isprintable() and
                v[0] not in "=+-@" for v in row), f"Empty or malformed field in record {line}")
        d = dict(zip(HEADER, row))
        key = d["study_id"]
        require(re.fullmatch("[a-z][a-z0-9_]*", key) and key not in ids, f"Invalid or duplicate ID: {key}")
        token = identity(d["source_url"])
        require(token not in sources, f"Duplicate primary source: {key}")
        ids[key] = token
        sources.add(token)
        text = note(base, d["project_note"])
        if key == "jax_impc" and "](Sources.md)" in text:
            text += note(base, "../control/Sources.md")
        citations = {identity(v) for v in re.findall(r"\]\((https://[^)\s]+)\)", text)}
        require(token in citations, f"Source not cited by its project note: {key}")
        flags = {d[q] for q in QUESTIONS}
        require(flags <= set(LABELS), f"Unknown question status: {key}")
        if "outside" in flags or d["species"].casefold() == "human" or key.startswith("shome_"):
            require(flags == {"outside"}, f"Outside-domain or index record mixed with direct tests: {key}")
        for q in QUESTIONS:
            counts[q][d[q]] += 1
            if d[q] == "yes":
                confirmed.add((key, q))
    for key, value in TARGETS.items():
        require(ids.get(key) == value, f"Missing or mismatched target source: {key}")
    require(confirmed == CONFIRMED, "Direct-evidence status changed. Review source and decision notes.")
    return len(ids), counts


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--folder", type=Path, default=Path(__file__).resolve().parent)
    base = parser.parse_args().folder.resolve()
    with (base / "evidence.csv").open(encoding="utf-8-sig", newline="") as f:
        records = csv.reader(f, strict=True)
        require(next(records, None) == HEADER, "Unexpected evidence register header")
        n, counts = check(base, records)
    for link in re.findall(r"\]\(([^)\s]+\.md)\)", note(base, "Evidence.md")):
        note(base, link)
    print(f"Verified {n} source entries and local citations. Entries may share cohorts.")
    for q, count in counts.items():
        print(q, " ".join(f"{label}={count[label]}" for label in LABELS))


if __name__ == "__main__":
    main()
