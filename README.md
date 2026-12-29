# Plywood & lumber cut lists

Plan a sheet or lumber purchase with four editable cut lists and a Python checker that runs offline with the standard library. Open the CSVs in Excel or Google Sheets, map the columns in your nesting software, or inspect the dimensioned bookcase DXF at 1:1 in LibreCAD or QCAD.

![Cut layout for the bookcase: two sides, a top, a bottom, four shelves and three rails on one 96 × 48 in sheet](examples/bookcase-sheet-1.svg)

*The bookcase below, cut from one 4×8 sheet. Gray areas are offcuts.*

| Project | Parts | Stock for the layouts below |
| --- | ---: | --- |
| [Open-back bookcase](templates/4x8-shop-bookcase-2d.csv) | 11 | One 96 × 48 in sheet, 23/32 in thick |
| [30 in base cabinet](templates/base-cabinet-30in-2d.csv) | 8 | One 96 × 48 in sheet of 23/32 in stock and one 34 1/2 × 30 in back cut from separate 1/4 in stock |
| [Workbench frame](templates/garage-workbench-2x4-1d.csv) | 13 | Five 96 in nominal 2×4s, measured 1 1/2 × 3 1/2 in |
| [Two-drawer shop cabinet](templates/shop-cabinet-metric-2440x1220-2d.csv) | 17 | One 2440 × 1220 mm sheet, measured 18 mm thick |

## Files

```text
templates/
  4x8-shop-bookcase-2d.csv
  base-cabinet-30in-2d.csv
  garage-workbench-2x4-1d.csv
  shop-cabinet-metric-2440x1220-2d.csv
examples/
  bookcase-sheet-1-sample.dxf
  bookcase-sheet-1.svg
reference/
  plywood-thickness-and-kerf-chart.md
scripts/
  check_cutlist.py
  LICENSE
LICENSE
```

## CSV format

```csv
Label,Length,Width,Qty,GrainLock,Material,Notes
```

```csv
Label,Length,Qty,StockLength,Material,Notes
```

- Use one unit per file. The checker reads filenames containing `metric` in millimetres and the rest in inches. Use `--unit` for a renamed file.
- Enter positive lengths on a 1/32 in or 1 mm grid. Inches can be decimals (`15.625`), fractions (`7/8`) or mixed numbers (`15 5/8`). Omit unit symbols. `Qty` is a positive integer. The supplied files use decimals to avoid spreadsheet date conversions.
- For sheets, `GrainLock=TRUE` puts `Length` along the sheet's long grain. `FALSE` allows a quarter turn. For lumber, `StockLength` is the full purchased length before trim.
- In a four-column sheet importer, paste the first four columns of the data rows for one material at a time, then set grain locks. A linear planner needs the stock length and the first three columns.
- Keep the header and fill every column. Quote notes containing commas. Each distinct `Material` uses a separate stock pool. The linear checker also groups by `StockLength`.
- Dimensions describe bare parts with square butt joints. Notes identify edges to band. If finished depth matters, deduct the band thickness from the corresponding core dimension. Check hardware clearances before cutting.

## Check a list

Run from the repository root with Python 3.10 or newer. No packages or network access are required.

```sh
python scripts/check_cutlist.py
python scripts/check_cutlist.py templates/garage-workbench-2x4-1d.csv --kerf 3/32
python scripts/check_cutlist.py templates/shop-cabinet-metric-2440x1220-2d.csv --unit mm --sheet 2440 1220 --kerf 2.2 --trim 5
python scripts/check_cutlist.py examples/bookcase-sheet-1-sample.dxf
```

The first command checks all CSVs and drawings. Exit codes are `0` for success, `1` for invalid files and `2` for command-line errors. CSV overrides use the file's unit. Trim includes the trim cut on **each** edge or end.

| Defaults | Kerf | Trim per edge |
| --- | ---: | ---: |
| Bookcase | 1/8 in | 1/4 in |
| Other inch lists | 1/8 in | 1/8 in |
| Metric lists | 3 mm | 5 mm |

**Reading the report.** Net area or length counts finished pieces. The checker rejects parts that cannot fit the trimmed stock, then reports two lower bounds per material. The first divides net demand by usable stock and rounds up. The second also allows for a gap `k` between adjacent parts. For axis-aligned rectangles, it compares the sum of `Qty × (Length + k) × (Width + k)` with `(usable length + k) × (usable width + k)`. For sticks, drop the width terms. A lower bound can underestimate a purchase when the shapes do not pack well. The layouts below show how these four lists fit.

## Shop layouts

### Bookcase · 30 W × 64 H × 11 1/2 D in

[Open the R12 drawing](examples/bookcase-sheet-1-sample.dxf) with one drawing unit equal to one inch. The origin is the lower left. The 96 in grain direction runs along X. Toggle `SHEET_OUTLINE`, `PARTS` and `LABELS` separately. The outlines show finished rectangles. The gaps already include kerf.

Rip four 11 1/2 in strips. Pair each side with a top or bottom on the first two strips. The third gives three shelves. The last gives one shelf and a 28 9/16 in blank for the three rails. The five equal openings check out at `64 − 3 7/16 − 6 × 23/32 = 56 1/4 in`, or 11 1/4 in each.

The DXF check covers this drawing convention only. It expects closed four-vertex R12 polylines, centered text, a 96 × 48 in outline and at least 1/8 in separation along X or Y. It also matches IDs, names and sizes to the bookcase CSV when both files retain their supplied paths. CSV overrides leave the drawing unchanged.

### Base cabinet · 30 W × 34 1/2 H × 24 D in

The sides run to the floor. The bottom and two flat top stretchers span `30 − 2 × 23/32 = 28 9/16 in`. A true 1/4 in back covers the rear edges without a rabbet. The 28 1/2 in shelf leaves 1/32 in on each side.

Crosscut three blocks measuring 34 1/2, 28 9/16 and 28 1/2 in along the grain. Rip the first into two 23 3/4 in sides. The second yields the bottom and three 4 in strips. Rip the shelf from the third. A square, pre-sized back offcut can replace a second full sheet.

### Workbench · 60 W × 24 D × 34 1/2 H in before the top

| 96 in sticks | Pieces from each stick (in) | Remaining per stick |
| ---: | --- | ---: |
| 2 | 60 + 31 | 4 1/2 in |
| 2 | 53 + 21 + 21 | 3/8 in |
| 1 | 31 + 31 + 21 | 12 3/8 in |

The remainders are what is left after trimming both ends and allowing a kerf after every piece. Check the two tight sticks for splits first. The upper rails stand on edge on top of the legs. The lower rails fit between the legs.

### Drawer cabinet · 500 W × 450 H × 418 D mm

Rip strips 450, 400, 150 and 150 mm wide. The 450 mm strip yields the back, two faces stacked across one 460 mm blank, and both drawer bottoms. The 400 mm strip yields both sides, top and bottom. Each 150 mm strip supplies two 350 mm sides and two 402 mm ends for one drawer.

The opening is 464 × 414 mm. Two 204 mm inset faces leave three 2 mm gaps vertically. The example allows 13 mm per side for 350 mm slides, giving a 438 mm box and 402 mm between its sides. Check your slide data sheet. The 18 mm applied case back sits outside the 400 mm sides.

## Thickness and kerf at a glance

| What to measure | Example |
| --- | --- |
| Nominal 3/4 in plywood | 23/32 in (18.26 mm) |
| Nominal 1/4 in plywood | Often 7/32 in (5.56 mm). The base cabinet assumes a full 1/4 in. |
| Full / thin table saw kerf | 1/8 / 3/32 in (3.175 / 2.381 mm) |
| Track saw kerf | 1.8 or 2.2 mm depending on blade and saw |

The [shop reference](reference/plywood-thickness-and-kerf-chart.md) includes metric tolerances, a scrap-cut measurement and examples of resizing parts. These lists cover stock sizing. Joinery details, fasteners, wall anchoring and load capacity depend on your build.

## License

[CC0 1.0](LICENSE) covers the templates, drawings, reference and README. The [Python checker](scripts/check_cutlist.py) uses the [MIT License](scripts/LICENSE).

## Interactive Viewer / Related Tools

I maintain [PlywoodCutList](https://plywoodcutlist.com/), where you can paste a sheet CSV or enter lumber cuts to preview layouts locally in your browser. Copy the header row too, and the planner reads the grain locks and material thickness. Switch to mm before pasting the metric list. The basic 2D and 1D planners are free to use without signing in, as is the [thickness and kerf chart](https://plywoodcutlist.com/guides/plywood-thickness-and-saw-kerf-chart).
