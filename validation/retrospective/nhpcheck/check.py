"""Independent support and missing-visit analysis of Ail et al., Figure 3C."""
from argparse import ArgumentParser
from hashlib import sha256
from itertools import product
from pathlib import Path

# Twice the visible grade. The six columns are D0, M1 to M5.
ROWS = {
    "Anterior": ((0,), (1, 2, 4, 6), (0, 6), (0,), (0,), (0, 1)),
    "Vitreous": ((0,), (2, 6), (1, 2), (2,), (1,), (1,)),
    "Opacity": ((0,), (2, 6), (2, 4), (4, 6), (2,), (2, 4)),
    "Posterior": ((0,), (2,), (2,), (4,), (2,), (2,)),
}


def need(ok, message):
    if not ok:
        raise ValueError(message)


def support_from_jpeg(path):
    from PIL import Image
    need(sha256(path.read_bytes()).hexdigest() ==
         "1cff91e3ec6bb32ecfbd95741b98b65efd9c430d8c6d99b2c0f9d17cb70e5fba",
         "Expected the NIH Figure 3 JPEG")
    im = Image.open(path).convert("RGB")
    need(im.size == (744, 719), "Dimensions")

    def red(x, y):
        r, g, b = im.getpixel((x, y))
        return r - max(g, b)

    for panel, low in (("Anterior", 496), ("Vitreous", 496), ("Opacity", 684), ("Posterior", 684)):
        shift = 205 if panel in ("Vitreous", "Posterior") else 0
        for i, center in enumerate((38, 66, 94, 122, 149, 177)):
            x = center + shift
            for cutoff in (65, 90, 115, 135):
                # Sample legal grade bands alone. The red legend near x=383,
                # y=393 falls between the grade 3 and 4 bands at the last visit.
                steps = set()
                for level in (0, 1, 2, 4, 6, 8):
                    y = round(low - level * 27.25 / 2)
                    if max(red(u, v) for u in range(x-4, x+4)
                           for v in range(y-3, y+4)) > cutoff:
                        steps.add(level)
                need(steps == set(ROWS[panel][i]), (panel, i, cutoff, steps))
    print("PASS all 24 high-group panel positions at four color thresholds")


def assignments(levels, smallest):
    # Four eye slots. None represents an unconfirmed grade, independently by visit.
    return [r for r in product((None,)+levels, repeat=4)
            if 4-r.count(None) >= smallest and set(r)-{None} == set(levels)]


def bounds(panel, start, end, sizes):
    def candidates(i):
        return assignments(ROWS[panel][i], sizes[i])
    pairs = set()
    falls = set()
    first = set()
    for a, b in product(candidates(start), candidates(end)):
        usable = [j for j in range(4) if a[j] is not None and b[j] is not None]
        pairs.add(len(usable))
        falls.add(sum(a[j] > b[j] for j in usable))
        first.add(b[0]-a[0] if 0 in usable else None)
    return pairs, falls, first


def main():
    cli = ArgumentParser()
    cli.add_argument("--image", type=Path)
    args = cli.parse_args()
    minimal = (0,)*6
    shared_exam = tuple(max(len(row[t]) for row in ROWS.values()) for t in range(6))
    all_four = (4,)*6
    need(shared_exam == (1, 4, 2, 2, 1, 2), "Lower limits by visit")
    for label, sizes, counts in (("Distinct grades only", minimal, set(range(5))),
                                 ("Shared exam", shared_exam, {2, 3, 4}),
                                 ("Complete", all_four, {4})):
        pairs, falls, first = bounds("Vitreous", 1, 5, sizes)
        need(pairs == falls == counts, label)
        need(first == ({-5, -1} if label == "Complete" else {-5, -1, None}), label)
        print(label, "M1 to M5 paired eyes, all falling", sorted(pairs))
    for start, end, counts in ((1, 2, {1, 2, 3, 4}), (2, 5, {1, 2, 3})):
        _, falls, first = bounds("Vitreous", start, end, all_four)
        need(falls == counts and 0 in first and max(first) == 0, (start, end))
        print("Complete", start, "to", end, "falling eyes", sorted(falls))
    need(bounds("Opacity", 1, 5, all_four)[2] == {-4, -2, 0, 2}, "Opacity")
    need(bounds("Posterior", 1, 5, all_four)[2] == {0}, "Posterior")
    print("PASS conditional bounds, with no assignment of a dot to an eye")
    if args.image:
        support_from_jpeg(args.image)


if __name__ == "__main__":
    main()
