# Corrected 7 mm hook collection

20 individual ornament STLs: 12 geometry-screen PASS and 8 REVIEW. All are included for inspection.

The hook has a 7 mm outer diameter, 4 mm inner diameter, 1.5 mm radial wall, 2.8 mm depth and 2.5 mm gap at the lower right. The continuous upper inner arc is the assumed branch contact surface. Each placement uses a 2 mm branch insertion sweep against anatomy.

The complete ornament bounds fit within the 160 mm practical envelope, inside the Bambu Lab A1 mini 180 mm build volume. No Bambu Studio slice, physical print, load test, or real hanging test was performed. Estimated thickness and mass are samples/approximations.

## Review pieces

- **femur**: initial-pose tilt under the stated contact/infill variants exceeds 2 degrees.
- **clavicle**: initial-pose tilt under the stated contact/infill variants exceeds 2 degrees.
- **atlas_C1**: a sampled sub-0.4 mm anatomical feature may be lost with the stock nozzle; initial-pose tilt under the stated contact/infill variants exceeds 16 degrees.
- **axis_C2**: initial-pose tilt under the stated contact/infill variants exceeds 16 degrees.
- **vertebra_T6**: a sampled sub-0.4 mm anatomical feature may be lost with the stock nozzle; initial-pose tilt under the stated contact/infill variants exceeds 16 degrees.
- **mandible**: initial-pose tilt under the stated contact/infill variants exceeds 16 degrees.
- **tibia**: initial-pose tilt under the stated contact/infill variants exceeds 2 degrees.
- **newborn_skull**: at least 5% of sampled inward-normal chords are below 0.8 mm; 0.4 mm nozzle may render these as one or two walls; a sampled sub-0.4 mm anatomical feature may be lost with the stock nozzle; fused STL has 2 components; source model contained 2 separate shell(s).

## Print considerations

The small hook and root must be physically tested, especially where the root was lifted to clear the branch insertion path. Per-piece root overlap, root lift, thickness samples, source, mass scenarios and 3D suspension assumptions are in Validation/validation.json; tabular data is in validation.csv. The thin features of some skulls and vertebrae may be lost with a 0.4 mm nozzle. The infant cranium is a 13-month-old specimen and retains two separate source components.

For a first print, inspect the femur and coupon in the slicer; femur remains REVIEW because worst calculated tilt exceeds 2°. The hook faces front, and the balance simulation assumes the branch contacts the upper inner arc.

## Attribution

BoneHub anatomy: Alavi and Asseln, Visible-Human-3d-Models, CC BY 4.0, https://doi.org/10.57967/hf/10464; uniformly scaled, oriented and fused with a hook. Sphenoid: BodyParts3D / DBCLS, CC BY-SA 2.1 JP, https://commons.wikimedia.org/wiki/File:BodyParts3D_FJ6485_Sphenoid_bone.stl. Baby cranium, 13m: Nevit Dilmen, CC BY-SA 3.0, https://commons.wikimedia.org/wiki/File:3DPX-003169_Baby_cranium_NevitDilmen.stl. Both are modified by scaling, orientation and hook union. Per-source details and hashes are in validation.json. Personal project only.
