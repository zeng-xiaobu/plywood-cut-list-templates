#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Check rectangular cut lists and the R12 sheet drawing used in this repository."""

import argparse
import csv
import glob
import io
import re
import sys
from collections import defaultdict
from fractions import Fraction as F
from itertools import combinations
from math import ceil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SHEET = "Label,Length,Width,Qty,GrainLock,Material,Notes".split(",")
BAR = "Label,Length,Qty,StockLength,Material,Notes".split(",")
BOOK = "4x8-shop-bookcase-2d.csv"
SAMPLE = "bookcase-sheet-1-sample.dxf"
TEMPLATES = (BOOK, "base-cabinet-30in-2d.csv", "garage-workbench-2x4-1d.csv",
             "shop-cabinet-metric-2440x1220-2d.csv")
GAP = F(1, 8)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def dimension(value, unit, *, setting=False):
    """Parse without rounding. Stock and part sizes must fall on the shop grid."""
    value = value.strip()
    if re.fullmatch(r"[0-9]*\.?[0-9]+", value):
        n = F(value)
    elif unit == "in" and re.fullmatch(r"(?:[0-9]+ )?[0-9]+/[0-9]+", value):
        whole, _, fraction = value.rpartition(" ")
        a, b = map(int, fraction.split("/"))
        require(b and (not whole or 0 < a < b), f"invalid fraction {value!r}")
        n = int(whole or 0) + F(a, b)
    else:
        raise ValueError(f"invalid {unit} dimension {value!r}")
    if not setting:
        require(n > 0, "dimensions must be positive")
        step = 32 if unit == "in" else 1
        grid = "1/32 in" if unit == "in" else "1 mm"
        require((n * step).denominator == 1, f"{value} is off the {grid} grid")
    return n


def read_list(path, unit):
    text = path.read_text(encoding="utf-8-sig")
    for i, line in enumerate(text.splitlines(), 1):
        require(line.strip() and line.isprintable() and "\ufffd" not in line,
                f"line {i}: blank or invalid characters")
    reader = csv.reader(io.StringIO(text, newline=""), strict=True)
    fields = next(reader, None)
    require(fields in (SHEET, BAR), "expected the exact 2D or 1D header (see README)")
    rows = []
    for values in reader:
        try:
            require(len(values) == len(fields), f"expected {len(fields)} fields")
            require(all(v and v == v.strip() and v.isprintable() for v in values),
                    "empty field, extra whitespace or multiline record")
            row = dict(zip(fields, values))
            require(re.fullmatch(r"[1-9][0-9]*", row["Qty"]), "Qty must be a positive integer")
            row["Qty"] = int(row["Qty"])
            for key in ("Length", "Width" if fields == SHEET else "StockLength"):
                row[key] = dimension(row[key], unit)
            if fields == SHEET:
                require(row["GrainLock"] in ("TRUE", "FALSE"), "use TRUE or FALSE for GrainLock")
            rows.append(row)
        except ValueError as exc:
            raise ValueError(f"line {reader.line_num}: {exc}") from exc
    require(rows, "no parts")
    return fields, rows


def report_list(path, args):
    unit = args.unit or ("mm" if "metric" in path.stem.lower() else "in")
    fields, rows = read_list(path, unit)
    metric = unit == "mm"
    k = dimension(args.kerf or ("3" if metric else "1/8"), unit, setting=True)
    default_trim = "5" if metric else ("1/4" if path.name == BOOK else "1/8")
    t = dimension(args.trim or default_trim, unit, setting=True)
    count = sum(r["Qty"] for r in rows)
    header = f"{len(rows)} rows, {count} parts | {unit}, kerf {k}, trim {t} per edge"
    groups = defaultdict(list)
    for r in rows:
        groups[r["Material"], r.get("StockLength")].append(r)
    lines = []
    total = minimum = 0
    if fields == SHEET:
        sizes = args.sheet or (("2440", "1220") if metric else ("96", "48"))
        length, width = (dimension(s, unit) for s in sizes)
        x, y = length - 2 * t, width - 2 * t
        require(min(x, y) > 0, "trim consumes the sheet")
        header += f" | sheet {length} x {width}"
    else:
        require(not args.sheet, "--sheet applies to 2D lists only")
    for (material, stock), group in groups.items():
        net = padded = 0
        if fields == BAR:
            x = stock - 2 * t
            require(x > 0, "trim consumes the stick")
            capacity, allowance = x, x + k
            material += f" / {stock} {unit}"
        else:
            capacity, allowance = x * y, (x + k) * (y + k)
        # Add one gap per axis to each rectangle AND to the usable envelope.
        # With axis-separated parts this charges internal gaps but no outer kerf.
        for row in group:
            a, q = row["Length"], row["Qty"]
            if fields == BAR:
                fits = a <= x
                net += q * a
                padded += q * (a + k)
            else:
                b = row["Width"]
                fits = (a <= x and b <= y) or (
                    row["GrainLock"] == "FALSE" and b <= x and a <= y)
                net += q * a * b
                padded += q * (a + k) * (b + k)
            require(fits, f"{row['Label']} does not fit the trimmed stock with its grain setting")
        bound = max(ceil(net / capacity), ceil(padded / allowance))
        lines.append(f"  {material}: {float(net):,.4f} {unit}{'^2' if fields == SHEET else ''}"
                     f" | trim only >= {ceil(net / capacity)}, with kerf >= {bound}")
        total += net
        minimum += bound
    measure = f"{unit}^2" if fields == SHEET else unit
    noun = "sheet" if fields == SHEET else "stick"
    if minimum != 1:
        noun += "s"
    lines.append(f"  Net {float(total):,.4f} {measure} | lower bound: {minimum} {noun}")
    return "\n".join([header, *lines])


def records(path):
    """Read ASCII DXF code/value pairs as sections of records starting at code 0."""
    lines = path.read_text(encoding="ascii").splitlines()
    require(len(lines) % 2 == 0, "unpaired DXF group")
    blocks = []
    for i in range(0, len(lines), 2):
        code, value = int(lines[i]), lines[i + 1].strip()
        if code == 0:
            blocks.append((value, []))
        else:
            require(blocks, "DXF must start with a record")
            blocks[-1][1].append((code, value))
    require(blocks and blocks.pop() == ("EOF", []), "missing final EOF")
    sections = {}
    section = None
    for kind, pairs in blocks:
        if kind == "SECTION":
            name = dict(pairs).get(2)
            require(section is None and name and name not in sections, "bad SECTION")
            sections[name] = []
            section = name
            if name == "HEADER":
                require([(9, "$ACADVER"), (1, "AC1009")] == pairs[1:3], "expected R12 AC1009")
        elif kind == "ENDSEC":
            require(section and not pairs, "bad ENDSEC")
            section = None
        else:
            require(section, f"unexpected record {kind}")
            sections[section].append((kind, pairs))
    require(section is None and "HEADER" in sections and "ENTITIES" in sections,
            "incomplete DXF sections")
    return sections


def check_point(x, y):
    require(0 <= x <= 96 and 0 <= y <= 48, f"out of bounds ({x}, {y})")


def read_drawing(path):
    sections = records(path)
    names = {dict(p).get(2) for kind, p in sections.get("TABLES", []) if kind == "LAYER"}
    require(names >= {"SHEET_OUTLINE", "PARTS", "LABELS"}, "missing layer definition")
    rects, labels, outline = [], [], []
    active = None
    for kind, pairs in sections["ENTITIES"]:
        tags = dict(pairs)
        layer = tags.get(8)
        require(len(tags) == len(pairs), f"duplicate group in {kind}")
        require(kind in ("POLYLINE", "VERTEX", "SEQEND", "TEXT"), f"unsupported entity {kind}")
        for code, value in pairs:
            if 10 <= code <= 18:
                check_point(F(value), F(tags[code + 10]))
            if 20 <= code <= 28:
                require(code - 10 in tags, "missing X coordinate")
            if 30 <= code <= 38:
                require(F(value) == 0, "expected a flat drawing")
            require(code not in (210, 220, 230), "custom extrusion is unsupported")
        if kind == "POLYLINE":
            require(active is None and layer in ("SHEET_OUTLINE", "PARTS"), "bad polyline layer")
            require(tags.get(70) == "1" and tags.get(66) == "1", "expected closed 2D polyline")
            active, vertices = layer, []
        elif kind == "VERTEX":
            require(active and layer == active and F(tags.get(42, "0")) == 0, "bad vertex or arc")
            vertices.append((F(tags[10]), F(tags[20])))
        elif kind == "SEQEND":
            require(active and layer == active and len(set(vertices)) == len(vertices) == 4,
                    "expected exactly four distinct vertices")
            xs, ys = zip(*vertices)
            require(len(set(xs)) == len(set(ys)) == 2, "not an axis-aligned rectangle")
            for (x, y), (u, v) in zip(vertices, vertices[1:] + vertices[:1]):
                require(x == u or y == v, "diagonal or crossed edges")
            target = rects if active == "PARTS" else outline
            target.append((min(xs), min(ys), max(xs), max(ys)))
            active = None
        else:
            require(active is None and layer == "LABELS" and tags[1], "invalid label")
            require(tags.get(72) == "1" and tags.get(73) == "2" and F(tags[40]) > 0,
                    "expected centered TEXT with positive height")
            labels.append((F(tags[11]), F(tags[21]), tags[1]))
    require(active is None and outline == [(0, 0, 96, 48)], "invalid sheet outline or open sequence")
    require(rects and len(labels) == len(rects), "expected one label per part")
    return rects, labels


def report_drawing(path):
    rects, labels = read_drawing(path)
    nearest = None
    for (a, b, c, d), (e, f, g, h) in combinations(rects, 2):
        gap = max(e - c, a - g, f - d, b - h)
        require(gap >= GAP, f"overlap or gap below 1/8 in at ({a}, {b}) and ({e}, {f})")
        nearest = gap if nearest is None else min(nearest, gap)
    centers = {(x, y): text for x, y, text in labels}
    require(len(centers) == len(labels), "duplicate label positions")
    expected = {}
    book = path.parent.parent / "templates" / BOOK
    match_csv = path.name == SAMPLE and book.exists()
    if match_csv:
        fields, rows = read_list(book, "in")
        require(fields == SHEET and sum(r["Qty"] for r in rows) == len(rects),
                "part count differs from the bookcase CSV")
        for r in rows:
            for _ in range(r["Qty"]):
                expected[len(expected) + 1] = (r["Label"], r["Length"], r["Width"])
    for a, b, c, d in rects:
        text = centers.get(((a + c) / 2, (b + d) / 2))
        require(text, f"missing centered label at part ({a}, {b})")
        if match_csv:
            match = re.fullmatch(r"([0-9]+) (.+)  -  (.+) x (.+) in", text)
            require(match, f"unrecognized bookcase label {text}")
            number, name, length, width = match.groups()
            require((dimension(length, "in"), dimension(width, "in")) == (c - a, d - b),
                    f"label dimensions differ from geometry: {text}")
            require(expected.pop(int(number), None) == (name, c - a, d - b), f"CSV mismatch: {text}")
    gap = f"{float(nearest):.4f} in" if nearest is not None else "n/a"
    match_info = " | CSV matched" if match_csv else ""
    return f"R12, 96 x 48 in | {len(rects)} parts, {len(labels)} labels | min gap {gap}{match_info}"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("files", nargs="*", type=Path, help="CSV or DXF paths (default: all examples)")
    parser.add_argument("--unit", choices=["in", "mm"], help="CSV units (default: mm for metric filenames)")
    parser.add_argument("--sheet", nargs=2, metavar=("LENGTH", "WIDTH"), help="override sheet dimensions")
    parser.add_argument("--kerf", help="CSV blade width, e.g. 3/32 or 2.2")
    parser.add_argument("--trim", help="CSV trim per edge or stick end, including trim cut")
    args = parser.parse_args()
    # A console that cannot show a character in a name must not fail a valid list.
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(errors="backslashreplace")
    files = []
    for path in args.files:
        # PowerShell passes wildcards literally. Never silently skip a missing file.
        matches = sorted(glob.glob(str(path))) if glob.has_magic(str(path)) else []
        files.extend(map(Path, matches or [path]))
    if not args.files:
        # Check additions as well as detecting a missing example.
        for folder, pattern, required in (("templates", "*.csv", TEMPLATES),
                                          ("examples", "*.dxf", (SAMPLE,))):
            directory = ROOT / folder
            bundled = {directory / name for name in required}
            files.extend(sorted(bundled.union(directory.glob(pattern))))
    errors = 0
    for path in files:
        try:
            suffix = path.suffix.lower()
            require(suffix in (".csv", ".dxf"), "expected .csv or .dxf")
            result = report_list(path, args) if suffix == ".csv" else report_drawing(path)
            print(f"OK {path.name} | {result}")
        except (OSError, ValueError, KeyError, csv.Error, ZeroDivisionError, OverflowError) as exc:
            errors += 1
            print(f"FAIL {path.name}: {exc}", file=sys.stderr)
    print(f"Checked {len(files)} files: {len(files) - errors} passed, {errors} failed.")
    return int(bool(errors))


if __name__ == "__main__":
    sys.exit(main())
