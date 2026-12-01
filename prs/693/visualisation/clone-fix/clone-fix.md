# Traveling-wave clone geometry fix — 2026-11-26

The user's Xbox run still produced an empty mesh after adding the explicitly requested 50 mm radius aperture. The regenerated input export includes APERTURE="CIRCLE(0.1)", but CLICG's nominal entrance and exit coincide. The initial aperture diagnosis was incomplete.

TravelingWaveRep's copy constructor copied only its TravelingWave base and default-initialized its owned Geometry. Thus cloning the element erased its configured length. RFCavityRep already copied its geometry correctly. Fixed TravelingWaveRep to initialize geometry(right.geometry), matching that established behavior. Doxygen states the geometry copy guarantee.

Added two regressions: the real representation's copy/clone preserve body length, arc length, startZ, aperture and independent geometry ownership; the mesh built from a finite-aperture cloned TW matches the original's nonempty vertices and triangles. Both fail against the original constructor (length zero, clone vertices0 vs original1152) and pass with the fix. The first test build needed component-wise triangle comparisons because Vector equality returns an expression; corrected before reproducing failures. No kernel, RF field formula or numerical tolerance changes.

The original and patched native executables were run on copies of the user's single_particle.in, particle.dat and field map under /tmp/opalx-xbox-visualisation-check. The original reproduced numVertices=[0,0]. The patched run produces numVertices=[1152,0], 1152 triangles for CLICG, type7, a positive nominal length of about0.233285m. PyVista reads1152points/1152cells and uniform RGBA[0,153,0,255] (TravelingWave green). Full before/after numeric statistics are identical across103rows; final energy9.971223558026091MeV. The two-rank run also produces the body and matches the one-rank statistics; see verification.json. Used configured OpenMPI test launcher options --oversubscribe --bind-to none after a bare2rank launch reported no available slots.

Full Clang Release/OpenMP build succeeds without warning/error records;173/173CTest registrations pass in67.92s, including MPI tests. Root formatting and diff checks pass; source/test diff reviewed. No source commit or push requested/performed for this fix.

Refreshed only the user's generated Python/VTK visualization files after verification: Desktop/xbox/data/single_particle_ElementPositions.py, its data-directory VTK, and the existing root-directory VTK. Original visualization files are backed up in desktop-before-refresh. Physics results, input, field map, particle file and other metadata are unchanged by this refresh. Future reruns must use the corrected executable or they will recreate empty meshes. Local corrected executable: /Users/adelmann/git/opalx-tps/build_openmp/bin/opalx.

A GUI/offscreen rendering attempt aborted in this tool environment after font-cache warnings; the noninteractive VTK read and geometry/color assertions pass. Interactive viewer display itself was not validated. No rendered image is claimed or supplied.

Revision-string caveat: both the user's output and the existing local build print revision276d460c0 from cached build metadata. That string alone does not establish the actual source revision used; local sources are the existing PR branch at95879c44b plus this uncommitted fix. Do not infer the user's checkout solely from that version string. The separately observed _3D.opal replacement-text defect is outside this geometry fix; that file was not changed.

Publication update: committed and pushed with explicit user authorization as `a813732ef4f994631cced384fd8ddade790601ca` to PR #693. Working tree is clean; PR head verified.
