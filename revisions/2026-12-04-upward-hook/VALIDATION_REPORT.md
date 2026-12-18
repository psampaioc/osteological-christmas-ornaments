# Revised osteological Christmas ornament set

Generated (UTC): 2026-12-04T19:29:18.993542+00:00

20 individual ornament STLs and three hook coupons are present. Geometry screening: 15 PASS, 5 REVIEW.

## Printer compatibility screen

The Bambu Lab A1 mini build volume is 180 × 180 × 180 mm. Every complete ornament fits within a conservative 160 mm envelope. The stock 0.4 mm nozzle was used as the feature-size reference; hooks use 1.5 mm radial walls (3.75 nozzle widths), 2.8 mm extrusion depth, and a 2.5 mm clear opening. The ornament and coupon STLs were re-opened and checked for finite coordinates, watertightness, consistent winding and valid volume.

This is geometry and build-envelope screening, not an actual Bambu Studio slice, print, strength test or tree-branch test. Sampled sub-0.4 mm anatomical features are listed as cautions; use a 0.2 mm nozzle where preserving these tiny details matters.

## Hook design and tests

The new hook is parametrically independent from the prior hook. Printable 7, 8 and 9 mm outer-diameter coupon STLs are included. Each has a 1.5 mm radial wall, 2.8 mm depth, at least 2.5 mm clear opening, 0.75 mm exposed stem, and rounded root transitions. The 8 mm hook is the default.

## Review items

- **clavicle**: initial-pose tilt under the stated contact/infill variants exceeds 2 degrees; worst simulated initial tilt 3.45° where available. STL is included under `STL/` and is labelled REVIEW in the catalogue.
- **atlas_C1**: a sampled sub-0.4 mm anatomical feature may be lost with the stock nozzle, initial-pose tilt under the stated contact/infill variants exceeds 16 degrees; worst simulated initial tilt 65.99° where available. STL is included under `STL/` and is labelled REVIEW in the catalogue.
- **vertebra_T6**: a sampled sub-0.4 mm anatomical feature may be lost with the stock nozzle, initial-pose tilt under the stated contact/infill variants exceeds 16 degrees; worst simulated initial tilt 28.99° where available. STL is included under `STL/` and is labelled REVIEW in the catalogue.
- **mandible**: initial-pose tilt under the stated contact/infill variants exceeds 16 degrees; worst simulated initial tilt 63.34° where available. STL is included under `STL/` and is labelled REVIEW in the catalogue.
- **newborn_skull**: at least 5% of sampled inward-normal chords are below 0.8 mm; 0.4 mm nozzle may render these as one or two walls, a sampled sub-0.4 mm anatomical feature may be lost with the stock nozzle, fused STL has 2 components; source model contained 2 separate shell(s); worst simulated initial tilt 14.09° where available. STL is included under `STL/` and is labelled REVIEW in the catalogue.

The mandible, C1 and T6 were tested at multiple root coordinates and four hook yaws. Their best one-hook placements remain visibly tilted in the mass-balance simulation; they remain review items. The mandible has a strong, clear single-root union but settles about 63° from its initial pose. A lower-tilt result would require a more substantial offset support/bridge, which has not been validated and is not included. Fibula root passes the mesh, overlap, opening and horizontal-balance checks.

## Dimensions, volume, mass, balance and mesh checks

`Validation/validation.csv` gives each scaled bone's actual width, height, depth, volume and sampled minimum/p05 thickness, root substrate thickness, root overlap, estimated 10/20/30% infill mass, balance contact and centre of mass, hanging tilt, fused components, boolean volume error, A1 Mini envelope fit and STL hash. The sampling method is not exhaustive; mass is a shell-equivalent estimate, not slicer output.

## Femur comparison

`Femur_Comparison/femur_previous_vs_revised.png` compares the preserved previous 80 mm legacy-hook STL and the revised 100 mm femur at a shared scale. The earlier ring had 16 mm outer diameter, 3.2 mm radial wall and 3.2 mm depth; the redesigned ring is 8 mm outer diameter, 1.5 mm radial wall and 2.8 mm depth. Exact STL and hook bounds, volumes, topology and hashes are in `Femur_Comparison/femur_mesh_metrics.json`.

## Source attribution

See `ATTRIBUTION.md`. The infant model available for this run is explicitly a 13-month-old baby cranium; it is not labelled as neonatal. No cyclopia skull or display stand is included.
