# Infant cranium and eyelet coupon — 0.2 mm nozzle test

This alternative test is for a Bambu Lab A1 mini with a **physically installed 0.2 mm nozzle**. Do not send these toolpaths with a 0.4 mm nozzle installed. The original 0.4 mm test remains available separately.

Open `Infant_Cranium_Coupon_A1Mini_0.2_Nozzle.3mf` as a project in Bambu Studio. The 3MF includes the infant cranium and coupon on one plate, settings and sliced toolpaths. If Bambu Studio requests a re-slice, re-slice before printing. In **Preview**, show the line-type legend and confirm that Support and Support interface paths are visible. If opening only an STL, supports are not embedded in that file: enable supports and slice again.

The slice assumes Generic white PLA, a textured PEI plate, the A1 mini 0.2 mm nozzle, 0.08 mm layer height, 4 walls, 15% infill and automatic tree supports from the build plate. Its generic profile uses 220 °C nozzle and 65 °C bed commands. Confirm the settings match the actual filament and plate; re-slice if they differ. Bambu Studio reports approximately 6 h 33 min and 12.6 g of PLA; purge and real conditions may change that.

`support_paths_02.png` is a simplified diagram drawn from the generated G-code: orange marks are support paths, blue marks are model and brim paths. It is not a substitute for Bambu Studio's exact layer preview. The corresponding 0.4 mm diagram is included for comparison.

A smaller nozzle may reproduce thin detail, but it does not fill the gaps in the anatomical source or guarantee the strength of the thin cranium, its bridge, or the eyelet. The original geometry and existing local reinforcements have not been changed. This is a physical test: inspect the first layer, supports, shell and eyelet; remove supports gently and check thread fit. No physical print or strength test has yet been performed. The cranium is a single piece and needs no glue or assembly.

Source attribution and license notices are in `ATTRIBUTION.md`.
