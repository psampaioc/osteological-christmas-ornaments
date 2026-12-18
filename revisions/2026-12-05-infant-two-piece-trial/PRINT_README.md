# Infant cranium — experimental two-piece test, 0.4 mm nozzle

This trial was prepared after the one-piece infant print failed around 13% with parts falling or lifting. It has not been physically printed. Its goal is more direct bed contact and a glueable joint; it does not guarantee success, and the original anatomical shell contains sub-nozzle features. The original one-piece STL and test remain unchanged.

## Before retrying

Cancel the failed job and wait for the bed and nozzle to cool. Remove loose debris, inspect the nozzle and surrounding parts visually for damage or material buildup, and clean and dry the textured plate. If the nozzle appears bent or loose, resolve that before another print. Inspect the finished coupon if it survived, including its hole and attachment; a good coupon alone does not prove the skull will succeed.

## Contents

Open `Infant_Cranium_Two_Piece_Trial_04mm.3mf` as a project in Bambu Studio. It contains **both halves and one eyelet test coupon on a single plate**, their settings and sliced toolpaths. `upper_with_eyelet.stl` and `lower.stl` are supplied as individual geometry; importing an STL alone will not preserve this project layout or support settings. The upper half contains the cranium's own eyelet; the separate rectangular coupon also contains an eyelet.

This 3MF is for a **Bambu Lab A1 mini with a physically installed 0.4 mm nozzle**, generic white PLA and a textured PEI plate. Settings: 0.12 mm layers, Arachne wall generator, 4 walls, 15% infill, a 6 mm outer brim and automatic tree supports restricted to the build plate. Generic profile commands are 220 °C nozzle and 65 °C bed. Confirm the printer, nozzle, filament and plate match; if not, select the correct profiles and re-slice.

In Preview inspect the first few layers, the support columns and interface, fragile anatomical features and the eyelet on the upper piece. If Bambu Studio invalidates the embedded slice, re-slice and inspect it again. The slicer returned no unsupported-overhang or outside-bed warning, but that is not proof of good adhesion, support removal, a clear printed eyelet or mechanical strength. Watch the first layers and stop if a piece lifts or is struck. Estimated print time is **2 h 47 min**, about **14.9 g** of PLA; purge and machine conditions can change these figures.

## Assembly and limitations

Allow the print to cool, remove the brims and supports carefully, then dry-fit the matching cut surfaces. The halves have no alignment pegs, so align the anatomy before applying a small amount of PLA-compatible adhesive according to its instructions. Lightly trim or sand only where needed. Keep adhesive out of the eyelet. The cut may leave a visible seam, and the shell, printed eyelet and glued joint remain structurally unproven. Check the bore with the intended 0.4–0.8 mm thread and test the joint gently before hanging.

Digital checks: each split half is a single connected watertight volume; their summed volume matches the original to within 0.001 mm³, and the geometric 1.99 mm bore probe has zero overlap. Each matching cut face has a computed area of approximately 129.5 mm², including small separated regions; this is geometric area, not proven glue strength. Thin regions may still be omitted or damaged. `first_layer_comparison.png` is a simplified diagram sampled from toolpaths, not an exact slicer preview. See `split_qa.json`, `slicer_result.json` and the repository engineering journal for details.

Source and license notices are in `ATTRIBUTION.md`.
