"""Read-only arithmetic from reported aggregates. No row-level observations."""
import csv
from pathlib import Path

with Path(__file__).with_name("aggregates.csv").open(encoding="utf-8", newline="") as source:
    rows = list(csv.DictReader(source))

data = {r["id"]:r for r in rows}
if len(data)!=len(rows) or len(data)!=16:
    raise ValueError("Missing or duplicated aggregate")


def compare(key):
    row = data[key]
    return float(row["first"]), float(row["second"])


def percent(key, expectation):
    x, y = compare(key)
    value = 100*x/y
    if data[key]["metric"] == "mean_microvolts":
        value -= 100  # difference of reported group means relative to second
    elif y != int(data[key]["reported_n"]) or not 0 <= x <= y:
        raise ValueError("Invalid denominator")
    if round(value, 1) != expectation:
        raise ValueError(f"Compare source values for {key}")
    print(f"{key}: {value:.1f}%")


for key, expected in (("must_photo",12.1),("must_edema",23.1),("erg_opposite",19.0),
                      ("erg_flash_a",-8.1),("erg_flash_b",-6.1),("erg_flicker_low",-40.0),
                      ("erg_flicker_mid",-36.6),("erg_flicker_high",-33.7)):
    percent(key, expected)

a,n = compare("must_edema")
b,m = compare("must_other")
if n!=m or n-a-b!=283:
    raise ValueError("Photographic endpoint denominator differs")
print("PASS 8 derived percentages and edema assessment denominator")
