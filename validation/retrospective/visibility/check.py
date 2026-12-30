"""Partial identification from reported retinal detachment counts. No individual records."""
from argparse import ArgumentParser
from hashlib import sha256
from itertools import product
from pathlib import Path
import re


def need(ok, message):
    if not ok:
        raise ValueError(message)


def check_pdf(path, inspect):
    need(sha256(path.read_bytes()).hexdigest() ==
         "31a68ffcb9270b2c3f33271739aed0d4a0893d9fa65f56fb29ecae620ba3774e",
         "Expected Schinagl 2017, LMU 22115")
    if not inspect:
        print("PASS PDF fingerprint")
        return
    from pypdf import PdfReader
    pdf = PdfReader(path)

    def page(printed):
        return re.sub(r"\s+", "", pdf.pages[printed+13].extract_text()).lower()

    need(len(pdf.pages) == 244, "Page count")
    need("intraoperativennetzhautablösung" in page(56) and
         "größerefaltigeabhebungen" in page(56), "Fold before surgery")
    need("beidreipferden" in page(58) and "bereitsfaltigeabhebungen" in page(58) and
         "aufgrunddermedientrübungnichtbeurteilbar" in page(58), "Discharge cases")
    need("50059141863547692018" in page(71) and "bei63augen" in page(71), "Figure 4.31")
    need(all(t in page(122) for t in ("652von654augen", "bei20augen", "14dieseraugen",
         "beieinemauge", "beidreiaugen", "zudenrestlichenzweiaugen")), "Discharge history")
    print("PASS PDF fingerprint and printed pages 56, 58, 71, 122")


def main():
    cli = ArgumentParser()
    cli.add_argument("--pdf", type=Path)
    cli.add_argument("--inspect", action="store_true")
    args = cli.parse_args()
    if args.inspect and not args.pdf:
        cli.error("--inspect needs --pdf")
    before = (500, 59, 14, 18, 63)  # Unremarkable, fold, detachment, scar, unreadable.
    after = (547, 69, 20, 18)
    n = sum(before)
    assessed = 652
    need(n == 654 == sum(after) and assessed == 563+69+20, "Source counts")
    need(after[2] == before[2]+1+3+2, "Reported timing")
    gained = {before[-1]-still_unreadable for still_unreadable in range(n-assessed+1)}
    need(gained == {61, 62, 63}, "Newly assessable")
    print("PAGE 122 newly assessable", sorted(gained), "overall")
    print("FIGURE 4.31 postoperative bars total", sum(after), "versus", assessed, "assessed")

    # Six additional records in this order: one intraoperative, three during
    # admission, two with no details. Reorder the three to place known folds
    # then known unreadability first. States describe the baseline only.
    visible, _, unseen_detached = range(3)
    pool = list(product(range(3), repeat=after[2]-before[2]))
    case_notes = [s for s in pool if s[0] == s[1] == visible and s[2] != visible]
    one_unreadable = [s for s in case_notes if s[3] == visible]
    onset = [s for s in case_notes if unseen_detached not in s[:4]]
    for label, subset, u, h in [
        ("Counts with 14 retained", pool, (0, 6), (0, 6)),
        ("Two baseline folds and one unreadable", case_notes, (1, 4), (0, 4)),
        ("Third discharge case also readable", one_unreadable, (1, 3), (0, 3)),
        ("Accept all four dates as onset", onset, (1, 4), (0, 2)),
    ]:
        ungraded = {len(s)-s.count(visible) for s in subset}
        hidden = {s.count(unseen_detached) for s in subset}
        need(ungraded == set(range(u[0], u[1]+1)), label)
        need(hidden == set(range(h[0], h[1]+1)), label)
        print(label, "| unreadable at baseline", u, "| possibly hidden at baseline", h)
    if args.pdf:
        check_pdf(args.pdf, args.inspect)


if __name__ == "__main__":
    main()
