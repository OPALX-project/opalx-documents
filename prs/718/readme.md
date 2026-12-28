Closes #717

## Purpose and merge order

Move particle, checkpoint, field and boundary I/O behind IPPL while keeping the HDF5 layouts used by OPALX input decks, restart files and analysis tools. OPALX defines the scientific records and restart rules. IPPL implements the file operations.

**Dependency:** merge [IPPL #643](https://github.com/IPPL-framework/ippl/pull/643) and [IPPL #644](https://github.com/IPPL-framework/ippl/pull/644) first. The default IPPL ref is now `master`. Until it contains the extensions, a default build will fail the capability check. Reviewers can select the tested revision in a fresh build directory.

```sh
cmake -S . -B build_openmp -DPLATFORMS=OPENMP -DOPALX_ENABLE_UNIT_TESTS=ON \
  -DIPPL_GIT_TAG=c4c9e9493c87463994e87b2f96b9e46fbedd87dc
cmake --build build_openmp
```

Local validation used `-DFETCHCONTENT_SOURCE_DIR_IPPL="$HOME/git/ippl-io"` at that revision. An existing CMake cache may still select IPPL 3.6.0.

For this PR only, the CSCS OpenMP, GH200 and MI300 builds and the required GitHub CPU serial job select `codex/standalone-h5part` from IPPL #644. The CSCS override covers both the mirrored PR ref and the merge queue. After IPPL #644 lands, remove these temporary overrides and rerun against IPPL master before merging OPALX.

All three CSCS platforms exclude nested Git metadata from Debug and Release build artifacts. The previous pipeline compiled successfully but the coordinator rejected the archives with HTTP 413. The exclusion retains fetched source files, libraries and CTest metadata for downstream jobs.

## Object ownership and I/O paths

```mermaid
classDiagram
    TrackRun --> DataSink : configures and closes
    DataSink "1" *-- "0..*" H5Writer : per container
    H5Writer ..> ParticleContainer : borrows
    H5Writer ..> IOWriter
    H5Writer ..> IOReader : restart
    LossDataSink ..> IOWriter
    LossDataSink ..> IOReader
    CheckpointFile ..> IOWriter
    CheckpointFile ..> IOReader
    H5BeamBeamDiagnosticsWriter ..> IOWriter
    Fieldmap ..> IOReader : detects
    FM3DDynamic ..> IOReader : loads
    BoundaryGeometry ..> IOReader : reads mesh
```

### Particle output and restart

- `DataSink` owns one phase-space writer per particle container when HDF5 output is enabled. Single-container output retains the base filename. Multi-container output uses the existing numbered stems. Follow-up tracks rebuild the bindings. A tracking scope guard releases borrowed attributes before bunch destruction.
- Remove `H5PartWrapper`, `H5PartWrapperForPT`, `H5FileSpace` and their compatibility constructors. Preserve OPALX column names, reference-particle attributes, units and optional spin data.
- Phase-space rewind retains the prefix through the checkpoint time in the direction of tracking. The boundary comparison uses 64 double-precision epsilons scaled by the time magnitude. Monitor rewind instead retains only records with `GlobalTrackStep` strictly below the checkpoint step because that step will run again. Invalid or decreasing step metadata raises an error.
- Loss output binds host buffers, including optional turn, bunch and polarization columns. Checkpoints preserve the v1 schema, including signed 32-bit bins and 64-bit IDs. The reader partitions global rows across the active ranks.

### Fields and boundary geometry

- Beam–beam diagnostics use standalone H5Block output, including split scalar components where the existing layout requires them.
- Field-map detection inspects the first step. Loading reads the final step and validates component types and grid agreement. Dynamic maps require E and H. Static maps require B and allow optional E. The legacy dynamic FAST conversion maps MV/m to V/m and MA/m to tesla using the vacuum permeability. Static maps use a FIELDMAP element.
- Each rank loads the full field map into host views and synchronizes the Kokkos device views before interpolation. This preserves replicated map storage. No interpolation kernel change is intended.
- Boundary input reads level zero of H5Fed triangle mesh 0. IPPL validates and broadcasts the mesh from rank zero. OPALX retains coordinate scaling, the longitudinal shift, voxelization and inward-normal construction.

### Build and compatibility limits

IPPL now handles H5hut discovery and linkage. The OPALX-specific finder, version override and installed-H5hut option are removed. H5hut remains a transitive backend dependency. Native HDF5 is still used for independent schema tests, a read-only append probe and the optional BandRF converter, whose E and H grids can have independent metadata. This PR does not add a user-selectable openPMD or ADIOS mode.

## Change size

Git line counts against the merge base with OPALX master, including comments and blank lines. The rows overlap.

| Scope | Added | Removed | Net |
| --- | ---: | ---: | ---: |
| C++ sources and headers under src | 1,225 | 3,474 | −2,249 |
| C++ including the BandRF tool | 1,308 | 3,685 | −2,377 |
| Unit tests and install checks | 1,126 | 459 | +667 |
| Entire OPALX PR | 2,500 | 4,470 | −1,970 |

## Validation

macOS, Clang 21, Release configuration with OpenMP, parallel HDF5 1.14.6 and Open MPI. Used one OpenMP thread per rank. All 15 focused CTest entries passed, including one- and two-rank coverage of boundary geometry, checkpointing, loss output, cyclotron probes, RK4 tracking, field maps and beam–beam diagnostics. Each focused entry finished in under 20 seconds. The separate installation test also passed, including an installed IPPL particle round trip on one and two ranks and CLI startup.

```sh
OMP_NUM_THREADS=1 OMP_PROC_BIND=false ctest --test-dir build_openmp \
  -R '^Test((BoundaryGeometry|CheckpointFile|CyclotronProbe|TrackRK4|LossDataSink)(MPI)?|BeamBeamDiagnosticsWriter(MPI2)?|FM3DDynamic|FM3DH5BlockMPI2|FieldmapElement)$' --output-on-failure
OMP_NUM_THREADS=1 OMP_PROC_BIND=false ctest --test-dir build_openmp -R '^opalx_install$' --output-on-failure
```

The self-contained geometry tests generate a multilevel HDF5 mesh, check remapped vertex IDs and transformed extents, and reject invalid references on every rank. A separate two-rank comparison checked every coordinate and triangle index against the legacy H5Fed reader.

| Existing geometry | Vertices | Triangles | Mismatches per rank |
| --- | ---: | ---: | ---: |
| CompactCyclotron | 46,486 | 93,024 | 0 |
| Pipe | 5,378 | 10,752 | 0 |

Also built the standalone BandRF converter and checked component ordering, origin, spacing and resonance frequency on generated 2 × 3 × 4 data. The full OPALX regression suite and GPU backends were not run.


