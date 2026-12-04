# Design decisions

## Sources and anatomy

Use existing anatomical meshes, with uniform scaling to the dimensions in `collection.csv`. Do not create anatomical geometry from scratch. Source versions, attribution and permitted uses must be recorded before distribution. The available infant cranium is labelled by its source as a 13-month specimen, not a neonate.

## Hook revisions

The supplied legacy hook has its gap at lower right and stem connected to its bottom endpoint. The 2026-12-04 miniature revision initially put the opening at the top; its results are preserved under `revisions/2026-12-04-upward-hook/` and are superseded. The corrected design reconstructs the legacy concept with a 7 mm outer diameter, 4 mm internal diameter, 1.5 mm radial wall, 2.8 mm depth, and 2.5 mm clear gap. The upper arc is continuous. The gap centre is 316.66 degrees in the front XY view, with +Y up, and the root is attached to the bottom endpoint. The surface root must overlap the bone and the branch insertion sweep must remain clear.

The 7 mm hook is used without 8 mm and 9 mm variants in the corrected run. Retaining a minimal stem can restrict the opening path alongside a broad bone; such cases need a geometry check rather than being silently approved.

## Validation and balance

A watertight single connected solid, nonzero union intersection, preserved opening and build envelope are geometry checks, not a physical strength test. The centre of mass changes with print infill. Simulations use a PLA shell/infill approximation and a 1–2 mm branch; they are illustrative and cannot establish actual print strength, real contact friction or slicer behaviour. The corrected lower-right hook is supported by its upper inner arc; the earlier top-opening hook's lower-contact balance results are historical only. Flag unresolved orientation, mesh or printable-feature issues.

## Printer

The Bambu Lab A1 mini has a 180 × 180 × 180 mm build volume and stock 0.4 mm nozzle. The geometry pipeline uses a conservative 160 mm envelope. Slicing and physical printing are separate steps; slender details and supports require inspection in the slicer.
