> **Correction, 2026-12-07:** The five-plate eyelet screen had a coordinate-system error for plates 2–5; its clearance claim is withdrawn. See [the correction](EYELET_SCREEN_CORRECTION.md). The original ZIP retains its historical report.

# Remaining ornaments — extra-support test and trays

These are **digitally sliced test projects, not physically approved prints**. The first and second infant-cranium print attempts demonstrated that the model can fail or deform even when it slices. Do not assume the rest will all print correctly on the first attempt. The adult cranium, atlas C1, vertebra T6 and sphenoid have sampled details below 0.4 mm; other thin or slender features can also break or be omitted. The femur, tibia and solid foot bones have thicker sampled sections, but still need physical testing. `print_risk_summary.csv` contains the sampled data; it is not an exhaustive minimum-thickness measurement.

## Recommended print order

1. Open **`01_Femur_and_Eyelet_Extra_Support_Test.3mf`** as a project in Bambu Studio and print its femur and coupon first. The model is 100 mm long; estimate: **47 minutes, 5.8 g**. Check bed adhesion, support removal, the femur's own eyelet and the coupon's thread fit and strength. No physical print has yet validated this profile.
2. If that test is satisfactory, open **`02_Remaining_Ornaments_Extra_Support_Five_Plates.3mf`**, select and inspect one plate at a time, and print the remaining collection. Its five plates contain all 19 non-infant ornaments, including another femur on plate 4.
3. To avoid a duplicate after a successful femur test, **skip plate 4 in the five-plate project** and instead open **`03_Plate_4_Alternative_No_Femur.3mf`**. This separate project contains sternum, tibia and clavicle only, already arranged and sliced. Estimate: **2 h 13 min, 17.1 g**. Do not also print the original plate 4 unless a second femur is wanted.

All projects retain the 0.4 mm nozzle and 0.12 mm layers. They assume an A1 mini, textured PEI plate and generic white PLA. Generic PLA profile commands are 220 °C nozzle and 65 °C bed. Verify the physically installed nozzle, actual plate and filament profile; re-slice if they differ. Projects use automatic tree supports restricted to the build plate and a 3 mm outer brim. Main trays and femur test use a 40° support threshold, smaller-overhang support enabled and closer, thicker branches. The alternate plate uses a 30° threshold because the 40° version placed support in the tibia eyelet's bore in a coarse screen. Support on build plate only can leave internal regions unreachable; inspect Preview. Some brim/support contact can mark a surface and may be difficult to remove.

## Main five plates

| Plate | Objects | Slicer estimate |
| --- | --- | --- |
| 1 | Mandible, sacrum, scapula | 5 h 05 min, 42.5 g |
| 2 | Adult cranium, hip bone, axis C2, vertebra L4 | 7 h 19 min, 62.1 g |
| 3 | Talus, vertebra T6, calcaneus, sphenoid | 4 h 49 min, 42.2 g |
| 4 | Sternum, femur, tibia, clavicle | 2 h 58 min, 23.8 g |
| 5 | Patella, atlas C1, rib 1, fibula | 2 h 35 min, 20.3 g |

Main five-plate total: about **22 h 46 min and 190.9 g**, excluding the optional femur test. Each object is intended as a one-piece print with a closed eyelet. The infant cranium is not included in these trays. Individual current ornament STLs remain in the repository under `assets/ornaments/`.

## What was checked

All 19 expected ornaments are present exactly once in the main project; the 3MF model geometry is byte-identical to the previous five-plate project. Each tray sliced without a reported unsupported-overhang or outside-bed warning. The slicer estimates more support time and the G-code contains more support extrusion on every main plate than the previous slice. This does not guarantee that all needed surfaces are supported or that the parts will survive support removal. The femur and alternate projects also sliced without those warnings. Slicer CRCs and embedded G-code hashes were checked. A coarse G-code **centerline-only** screen found no extrusion in the central core of any of the 19 eyelet bores, the femur test bore, or the three alternate-tray bores. It ignores extrusion width and other physical effects and does not guarantee a usable printed opening.

A headless slicer was used; no graphical Bambu Studio preview or physical test was completed. Open each 3MF as a project, inspect Preview and the eyelets, and re-slice if settings change. Watch first layers and stop if a part lifts or is struck. Remove supports gently and confirm each eyelet and intended thread fit before hanging.

`infant_eyelet_location.png` shows the eyelet's intended position on the infant model at the crown near the central suture. A photo of the physical print alone cannot establish whether the eyelet is hidden by support, damaged or missing. See the engineering journal for the reported failure, the separate experimental two-piece infant option and the limits of these checks. Attribution and licenses are in `ATTRIBUTION.md`.
