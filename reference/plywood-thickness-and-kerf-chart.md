# Plywood thickness and saw kerf

Use the measured panel thickness to size a joint. Use the width of the cut to work out what fits on a sheet. Keep both numbers on the cut list.

## North American plywood

These are common undersize examples, rounded to 0.01 mm. A nominal size alone tells you very little about the fit of a dado. Check several points on each sheet with calipers, then test the joint on a scrap from the same batch.

| Sold as | Example measured | Decimal inches | Millimetres |
| --- | --- | ---: | ---: |
| 1/4 in | 7/32 in | 0.21875 | 5.56 |
| 3/8 in | 11/32 in | 0.34375 | 8.73 |
| 1/2 in | 15/32 in | 0.46875 | 11.91 |
| 5/8 in | 19/32 in | 0.59375 | 15.08 |
| 3/4 in | 23/32 in | 0.71875 | 18.26 |

[Inch Calculator](https://www.inchcalculator.com/actual-plywood-thickness-size/) explains why retail and measured sizes vary. The examples above use a 1/32 in reduction.

**Between two sides.** For a butt joint, subtract the thickness of each side from the outside width. On the [30 in cabinet](../templates/base-cabinet-30in-2d.csv), `30 − 23/32 − 23/32 = 28 9/16 in`. A shelf that needs 1/32 in of play at each end finishes at 28 1/2 in. For a captured panel, add back both dado depths before allowing for fit.

**Applied back.** The example uses a full 1/4 in back laid over the rear edges. To keep a 24 in outside depth with a 7/32 in back, change both side depths and the bottom depth to `24 − 7/32 = 23 25/32 in`. Recheck the rear stretcher position and shelf setback. A recessed back needs its own joint dimensions.

## Metric plywood

The [Koskisen plywood handbook, table 2-2](https://koskisen.fi/wp-content/uploads/materials/HandBook-of-Koskisen-Plywood-2.pdf#page=4) gives both sets of limits below. Values are in mm. Confirm the product and grade with your supplier before using a range.

| Nominal | EN 315 range in the handbook | Finnish plywood example | Example deviation |
| ---: | ---: | ---: | ---: |
| 12 | 11.2–12.6 | 11.5–12.5 | −0.5 to +0.5 |
| 15 | 14.2–15.7 | 14.3–15.3 | −0.7 to +0.3 |
| 18 | 17.1–18.7 | 17.1–18.1 | −0.9 to +0.1 |

The [drawer cabinet](../templates/shop-cabinet-metric-2440x1220-2d.csv) assumes 18 mm throughout. At 17.5 mm, the opening in a 500 mm case grows from 464 to 465 mm. If the slides still need 13 mm per side, the drawer box becomes 439 mm wide and the pieces between its sides become `439 − 2 × 17.5 = 404 mm`. Recalculate the faces and bottoms as well.

## Saw kerf

| Saw and blade example | Kerf in inches | Kerf in mm | Loss over eight cuts |
| --- | ---: | ---: | ---: |
| Table saw, full kerf | 1/8 (0.125) | 3.175 | 25.40 mm |
| Table saw, thin kerf | 3/32 (0.09375) | 2.38125 | 19.05 mm |
| Track saw, Festool TS 55 R | ≈0.0866 | 2.2 | 17.60 mm |
| Track saw, Festool TSC 55 K | ≈0.0709 | 1.8 | 14.40 mm |

See [Woodcraft's kerf comparison](https://www.woodcraft.com/blogs/shop-knowledge-guides/choosing-the-right-table-saw-blades) and [Festool's model-specific blade guidance](https://www.festoolusa.com/accessories/saws/saw-blades/circular-plunge-cut-saw-blades). The two track saw examples use different blade specifications. Check the saw manual before selecting a blade.

**Measure one cut.** Subtract the widths of both remaining pieces from the width of the original scrap. For example, `300.0 − 101.4 − 196.4 = 2.2 mm`. Repeat and average the results if the readings vary. The blade plate can be thinner than the path swept by the teeth.

**Count the cuts.** Three adjacent parts have two internal gaps. If a strip of waste remains, another cut separates it. In the bookcase DXF, a 95 1/2 in trimmed strip yields a 64 in side and a 28 9/16 in top. Two 1/8 in cuts leave `95 1/2 − 64 − 28 9/16 − 2 × 1/8 = 2 11/16 in`. The trim allowance already includes the cuts at the factory edges.
