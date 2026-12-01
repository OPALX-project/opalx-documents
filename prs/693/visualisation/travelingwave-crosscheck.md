# TRAVELINGWAVE visualization cross-check — 2026-11-26

User reports missing visualization in /Users/adelmann/Desktop/xbox/data. Examined input single_particle.in, generated single_particle_ElementPositions.py and matching VTK, plus current PR #693 source at 95879c44b. No source or user input/output edits made.

The generated Python contains numVertices=[0,0], empty triangle lists, and color=[7,0]. Compressed vertex data decodes to zero bytes. VTK contains POINTS 0 and CELLS 0. The first element is CLICG TRAVELINGWAVE (mesh type7), the second is MON_END MONITOR (other/type0). TravelingWave is present in the Python legend and green VTK color lookup. This is missing geometry, not an unrecognized element keyword.

The input defines a positive CLICG length and no APERTURE. OpalElement defaults to ELLIPTICAL {1e6,1e6}; ElementBase has the same default. MeshGenerator::add generic branch builds geometry only when both aperture half-sizes are finite, positive and below1e6. The default sentinel fails that test. The switch still assigns TRAVELINGWAVE/type7, so the element is recorded with an empty mesh. The same path affects RFCAVITY without a bounded aperture. The monitor has no body mesh in this path.

Recommended fix: provide a bounded display-only RF envelope when the tracking aperture is unbounded, using a documented fallback analogous to existing SBEND support handling. Preserve supplied finite apertures and the tracking/physics configuration. Add regressions for default/finite RF apertures and generated nonempty VTK with TravelingWave color. Do not add an APERTURE to the physics input merely to make visualization appear, since it changes particle acceptance. The 1-D RF field map does not establish a physical outer cavity radius.

Cross-check complete; implementation not requested in this turn. Source pointers: MeshGenerator.cpp bounded aperture test around201, TW dispatch214, type assignment247, Python legend520. Input TW definition line57; generated counts line7. Actual output evidence saved in xbox-mesh-audit.json.
