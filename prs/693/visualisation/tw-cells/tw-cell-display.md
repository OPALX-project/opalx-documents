# Traveling-wave cell display — 2026-11-26

User asked for a TW visualization resembling the supplied photograph of rounded accelerating cells, including the actual number of cells. Implemented on the existing PR #693 checkout at95879c44b plus the earlier uncommitted geometry-copy fix. No commit or push requested/performed.

## Display model

Added a read-only TravelingWave::getNumCells() accessor. MeshGenerator::add reads the configured count for finite elliptical or rectangular apertures. Replaced the fixed eight stepped tube sections with a single closed hollow surface of revolution: exactly NUMCELLS rounded bulges, short constant-radius necks, an inlet and outlet beam pipe/flange, and a straight through-bore. Adjacent cells share ring vertices; there are no overlapping per-cell tube walls. Surface normals face outward, including annular end caps and the inner bore.

The nominal body remains z=0..L in the element frame and uses the existing placement transform once. Pitch is L/(NUMCELLS+2), reserving one pitch for each schematic end section. The largest transverse radius is capped at0.8*pitch and at the supplied aperture, scaling both semi-axes together to preserve ellipticity. This keeps a long many-cell structure legible and gives photo-like proportions rather than thin washers when the input uses a large tracking aperture. Cell shoulders use a smooth sine-squared radial blend into the neck. These are schematic visual proportions, not mechanical dimensions inferred from an RF field map. Mode, field support, RF equations, physical aperture, acceptance and tracking are unchanged. Invalid nonpositive/nonfinite dimensions, invalid counts and unrepresentable unsigned mesh sizes produce an empty display mesh. Existing unbounded-aperture handling is retained.

Doxygen documents the getter and display conventions, units, count semantics, radius cap and failure behavior. All source/documentation changes remain in the existing source headers; task Markdown stays in prs/693.

## Tests and verification

- Configured cell count can be read back and survives the real representation's copy/clone (the pending geometry-copy fix is retained).
- Geometry-based bulge counting for1,2,9,26cells and two aperture sizes/aspect ratios, including pitch-limited and aperture-limited radii.
- Finite vertex coordinates, unchanged nominal length and transverse bounds, valid triangle indices, nonzero face area, every edge shared by two oppositely directed faces, and positive signed enclosed volume.
- Both supported aperture shapes dispatch to a NUMCELLS-aware TW body while leaving aperture/count/geometry unchanged.
- Invalid lengths/radii/counts and extreme index counts are rejected without allocating the large mesh.
- Updated an existing TestSolenoid TW export snapshot that assumed the former fixed1152vertices. It now checks serialized output for2and26cells, preserving TW type7/green. The first full run failed only that old snapshot; it was corrected and the full suite rerun.
- Final full Clang Release/OpenMP build passes with no warning/error records. **173/173 CTest registrations pass**, including MPI tests, in10.38s. No timeout or numerical tolerance changes. Formatting, diff check and final review pass.
- Focused Doxygen check for MeshGenerator.h and TravelingWave.h produces zero warnings.

Copied the current Xbox input and field/particle files to isolated temporary run directories. Both native one-rank and two-rank runs complete using the established OpenMPI launcher options for multi-rank execution. Generated geometry independently counts26bulges,15372vertices and30744triangles, with TravelingWave green. Full103-row statistics match the previous shape exactly, and one/two-rank results match exactly: max absolute difference0, final energy9.971223558026091MeV. Detailed coordinates/counts/results are in verification.json. verify_xbox.py and render_mesh.py are reproducible diagnostic scripts; source runs and logs are saved here.

The preview xbox-26-cells.png is an orthographic shaded projection of actual exported triangles, rendered with Matplotlib without a GUI/VTK rendering context. Hidden interior bore faces are culled for painter rendering. It is not an interactive viewer screenshot. The VTK file is independently read/checked with PyVista.

## User files and remaining state

After passing checks, refreshed Desktop/xbox/data/single_particle_ElementPositions.py and its VTK, plus the existing root-directory VTK. Previous files backed up in desktop-before-cell-shape. User input, field map, particle source and tracking outputs were left unchanged. These refreshed files are ready to view. Future simulations need the corrected local executable or a build containing these changes; the previously used executable may regenerate the old geometry. Local build: /Users/adelmann/git/opalx-tps/build_openmp/bin/opalx.

Source changes are uncommitted:8files total including the earlier clone fix. CUDA/HIP rendering/execution of the visualization changes has not been checked; the mesh generator is host-only. The other generated _3D.opal replacement-text defect remains outside this task.

Publication update: committed and pushed with explicit user authorization as `a813732ef4f994631cced384fd8ddade790601ca` to PR #693. Working tree is clean; PR head verified.
