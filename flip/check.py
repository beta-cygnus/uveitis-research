"""Recheck the two selected pairs in Hu et al., Figure 1T.

Default replay takes the recorded pixel readings as inputs. Optional --pdf
checks local colour/ink support on the exact published raster. No downloads.
"""
import argparse
import hashlib
import io
from itertools import product
from pathlib import Path

SHA = "a984c96562d3c70bfcf331461e6d0dc65f4c0187ad576301d422ecb8e0fd9703"
# Pixel centres in the 4094 x 2197 embedded image. Origin at top left.
# Consecutive selected x positions, then y for black (L) and green (R).
PAIRS = (((2391, 650, 889), (2406, 889, 650)),
         ((2641, 650, 889), (2682, 889, 650)))
X = (2299.5, 2758.5)    # day 0, day 90
Y = (889.5, 650.5)      # clinical score 0, score 1


def check(ok, reason):
    if not ok:
        raise ValueError(reason)


def value(x, axis, span=1):
    a, b = axis
    return span*(x-a)/(b-a)


def envelope(x, axis, span=1, radius=1):
    # Perturb each calibration anchor and point separately. Extremes of
    # linear-fractional interpolation with fixed denominator sign are at corners.
    z = [value(x+i, (axis[0]+j, axis[1]+k), span)
         for i, j, k in product((-radius, radius), repeat=3)]
    return min(z), max(z)


def reading(point):
    x, left, right = point
    # Use half-step spacing solely for the rounding sensitivity check.
    values = [value(y, Y) for y in (left, right)]
    grades = tuple(round(2*z)/2 for z in values)
    for y, grade in zip((left, right), grades):
        low, high = envelope(y, Y, radius=3)
        check(grade-.25 < low <= high < grade+.25, "grade rounding is ambiguous")
    return x, grades


def verify_image(jpeg):
    from PIL import Image
    check(hashlib.sha256(jpeg).hexdigest() == SHA, "unexpected embedded image")
    im = Image.open(io.BytesIO(jpeg)).convert("RGB")
    check(im.size == (4094, 2197), "unexpected dimensions")
    # Inspect 13 x 13 squares. Ignore the central horizontal band for
    # darkness, so an axis line alone is not treated as a black marker.
    green_counts = []
    for pair in PAIRS:
        for x, left, right in pair:
            for y in (left, right):
                green = black = 0
                for dx, dy in product(range(-6, 7), repeat=2):
                    r, g, b = im.getpixel((x+dx, y+dy))
                    green += g-max(r, b) > 34
                    black += abs(dy) >= 3 and max(r, g, b) < 126
                if y == left:
                    check(green < 8 and black > 18, "left mark unsupported")
                else:
                    check(green > 40, "right mark unsupported")
                green_counts.append(green)
    print("Local image verified. Green pixel counts (alternating L,R)", *green_counts)


def verify_pdf(path):
    from pypdf import PdfReader
    doc = PdfReader(path)
    obj = doc.pages[3]["/Resources"]["/XObject"]["/Im1"]
    check(obj["/Filter"] == "/DCTDecode", "expected one JPEG")
    verify_image(obj._data)


def replay():
    count = 0
    for a, b in PAIRS:
        x0, (l0, r0) = reading(a)
        x1, (l1, r1) = reading(b)
        check(envelope(x0, X, 90)[1] < envelope(x1, X, 90)[0], "order ambiguous")
        check((l1-l0, r1-r0) == (-1, 1), "opposite directions not confirmed")
        check(l0+r0 == l1+r1 == 1, "sum changed")
        count += 1
        print(f"Day {value(x0, X, 90):.2f} to {value(x1, X, 90):.2f}"
              f" | L {l1-l0:+g}, R {r1-r0:+g}, sum {l1+r1-l0-r0:+g}")
    check(count == 2, "unexpected number of selected intervals")
    print("Two selected cancellations in one curve pair. No rate estimated.")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--pdf", type=Path, help="local PMC9196886.1 article PDF")
    options = p.parse_args()
    if options.pdf:
        verify_pdf(options.pdf)
    replay()
