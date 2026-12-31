"""Check the saved R5 evidence with Python 3.10+. Run from any directory."""
from pathlib import Path
from urllib.parse import unquote
import csv
import re

root = Path(__file__).resolve().parent


def check(ok, label):
    if not ok:
        raise ValueError(label)


def rows(name):
    with (root / "Simulation" / name).open(encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


for page in root.rglob("*.md"):
    for link in re.findall(r"\]\(([^)]+)\)", page.read_text("utf-8-sig")):
        if not link.startswith(("https:", "http:", "#")):
            check((page.parent / unquote(link.split("#")[0])).exists(), (page, link))

images = list((root / "portfolio/altium/R5").glob("*.png"))
check(len(images) == 7, "gallery size")
for image in images:
    check(image.read_bytes().startswith(b"\x89PNG\r\n\x1a\n"), image)

cad = root / "Design/R5"
pins = sorted((cad / "Compiled.csv").read_text().splitlines())
check(len(set(pins)) == len(pins) == 93, "compiled contacts")
check(pins == sorted((cad / "Physical.csv").read_text().splitlines()), "PCB contacts")

cases = rows("R5/Corners/Strips.csv")
check(len(cases) == 32 and all(float(c["Z_mohm"]) <= 12.5 and
      float(c["B_mV"]) <= 25 and 1.14 <= float(c["A_min"]) <=
      float(c["A_max"]) <= 1.26 for c in cases), "strip corners")
burst = next(c for c in rows("R5/Events/Events.csv") if c["case"] == "05_Strips")
check(round(float(burst["b_mV"]), 2) == 9.93, "R5 burst")
extra = rows("R5/Budget/Frequency.csv")
check(len(extra) == 16 and sum(float(c["Amin_extra_stress_V"]) < 1.14
      for c in extra) == 9, "unselected failures")
pairs = rows("R5/P01/Selected.csv")
check(len(pairs) == 33 and min(float(c["a_lo"]) for c in pairs) == 1.140223,
      "selected divider minimum")
print("Verified local links, seven images, 93 contacts, corners, burst and divider evidence.")
