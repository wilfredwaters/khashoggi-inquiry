#!/usr/bin/env python3
"""Part I of A/HRC/41/CRP.1 (the timeline), from PDF to data/report.json.

    python3 tools/extract_report.py report.pdf

Font size tells the parts apart: 15 is the text, 18 a heading; footnotes
and their numbers are smaller. Tables sit between a "Table" line and the
next numbered paragraph and are left out. UN documents issued under a
symbol are in the public domain (ST/AI/189/Add.9/Rev.2).
"""
import json
import re
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "data" / "report.json"
PAGES = (35, 52)
FIRST, LAST = 68, 161
TEXT, HEADING = 15, 18


def lines(pdf):
    """Yield (size, left, text) for each printed line, in reading order."""
    with tempfile.TemporaryDirectory() as d:
        subprocess.run(["pdftohtml", "-xml", "-i", "-f", str(PAGES[0]), "-l", str(PAGES[1]), pdf, f"{d}/r"], check=True, stdout=subprocess.DEVNULL)
        root = ET.parse(f"{d}/r.xml").getroot()
    size = {f.get("id"): int(f.get("size")) for f in root.iter("fontspec")}
    for page in root.iter("page"):
        for t in page.iter("text"):
            yield size[t.get("font")], int(t.get("left")), "".join(t.itertext())


def parse(pdf):
    out, open_para, table = [], None, False
    for size, left, text in lines(pdf):
        if size == HEADING and text.strip():
            if out and "h" in out[-1]:
                out[-1]["h"] += " " + text
            else:
                out.append({"h": text})
            open_para = None
            continue
        if size != TEXT:
            continue

        number = re.match(r"^\s*(\d{2,3})\.\s*(.*)$", text)
        if number and int(number[1]) == (open_para["n"] if open_para else max([p["n"] for p in out if "n" in p], default=FIRST - 1)) + 1:
            open_para = {"n": int(number[1]), "t": number[2] + " "}
            out.append(open_para)
            table = False
            continue
        if re.match(r"^\s*Table [A-Z]:", text):
            table = True
        if open_para and not table:
            open_para["t"] += text
    for p in out:
        key = "h" if "h" in p else "t"
        p[key] = re.sub(r"\s+", " ", p[key]).replace(" .", ".").replace(" ,", ",").strip()
    return [p for p in out if "h" in p or FIRST <= p["n"] <= LAST]


if __name__ == "__main__":
    parts = parse(sys.argv[1])
    OUT.write_text(json.dumps(parts, ensure_ascii=False, indent=1), encoding="utf-8")
    nums = [p["n"] for p in parts if "n" in p]
    print(len(nums), "paragraphs", nums[0], "to", nums[-1], "missing", sorted(set(range(FIRST, LAST + 1)) - set(nums)))
