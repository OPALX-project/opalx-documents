# Selectable openPMD phase-space output for OPALX

Design proposal for [OPALX #718](https://github.com/OPALX-project/OPALX/pull/718) and [IPPL #644](https://github.com/IPPL-framework/ippl/pull/644). The input syntax below is proposed. Existing decks keep their current output.

## Recommendation

Add one OPALX setting, `PSFORMAT`, for phase-space dumps. Give users a choice of the current OPALX layout, openPMD on HDF5, or openPMD on ADIOS2 BP5. Start with HDF5 to validate the data model independently of the storage technology. Use the same mapping for BP5. Keep restart checkpoints, losses, beam–beam meshes, field-map and geometry input, and SDDS diagnostics unchanged.

| Proposed deck line, choose one | Output | Reader |
|---|---|---|
| `OPTION, PSFORMAT="OPALX";` | Existing HDF5 file with `Step#N` groups, default | Existing OPALX tools |
| `OPTION, PSFORMAT="OPENPMD_HDF5";` | File-based series `data_%T.h5` | openPMD-api with HDF5 |
| `OPTION, PSFORMAT="OPENPMD_BP5";` | File-based series `data_%T.bp5` | openPMD-api with ADIOS2 |

The two HDF5 layouts are incompatible with each other's schema-specific readers. A generic HDF5 viewer can inspect both. BP5 here means output to disk. Streaming would require a different reader and lifecycle contract.

## What other codes do

| Example | Documented practice | Implication for OPALX |
|---|---|---|
| [ImpactX beam monitors](https://impactx.readthedocs.io/en/latest/dataanalysis/dataanalysis.html) | A beam monitor samples canonical coordinates including arrival-time and energy variables relative to a reference particle. | Save the reference state and coordinate convention. OPALX mechanical momentum and spatial z require a physical transformation before comparison with ImpactX. |
| [WarpX diagnostics](https://warpx.readthedocs.io/en/latest/usage/parameters.html) | Diagnostic format, openPMD storage backend and iteration encoding are separate settings. | Expose three presets while IPPL fixes the encoding. Separate the settings later if more combinations become useful. |
| [PIConGPU checkpointing](https://picongpu.readthedocs.io/en/latest/usage/plugins/checkpoint.html) | Restart involves simulation state beyond a particle snapshot, including random-number state where applicable. | Keep the OPALX checkpoint as the source of restart state. A readable diagnostic alone does not demonstrate restart equivalence. |
| [openPMD-viewer](https://openpmd-viewer.readthedocs.io/en/latest/) | Python tools expose time-series and particle analysis. | Test a real analysis workflow. Check custom records and units through the lower-level [openPMD-api](https://openpmd-api.readthedocs.io/en/latest/) first. |

The [base standard](https://github.com/openPMD/openPMD-standard/blob/latest/STANDARD.md) defines how readers discover records, dimensions, scales and iterations. It does not resolve accelerator coordinate conventions. Target base openPMD with documented OPALX records first. Evaluate the [ED-PIC extension](https://github.com/openPMD/openPMD-standard/blob/latest/EXT_ED-PIC.md) separately before advertising compatibility with tools that assume its weighting conventions.

## Proposed implementation

```mermaid
classDiagram
    Option --> Options : parses PSFORMAT
    TrackRun --> DataSink : opens and closes output
    ParallelTracker --> DataSink : requests snapshot
    DataSink "1" o-- "*" PhaseSpaceWriter : one per container
    class PhaseSpaceWriter {
        <<interface>>
        writePhaseSpace()
        close()
    }
    PhaseSpaceWriter <|.. H5Writer
    PhaseSpaceWriter <|.. OpenPMDPhaseSpaceWriter
    H5Writer --> IOWriter : standalone H5Part
    OpenPMDPhaseSpaceWriter --> IOWriter : particle series
    IOWriter --> H5hut : legacy
    IOWriter --> OpenPMD : series
    OpenPMD --> HDF5
    OpenPMD --> ADIOS2_BP5
```

**OPALX owns the scientific mapping.** Add a validated enum in `src/Utilities/Options` and a predefined string in `src/BasicActions/Option.cpp`. Select the writer in `TrackRun` through a small factory. Pass the restart context at construction so only the legacy implementation calls rewind. Rename the phase-space entry point in `DataSink` and its tracker call sites to reflect both formats. Keep the existing per-container filtering, moments and sample time. Close borrowed bindings before replacing a container.

Keep `PSDUMPFREQ`, `C0PSDUMPFREQ`, `RANKDUMP` and `EBDUMP` independent of format. Preserve the current default `ENABLEHDF5=TRUE`. For legacy output, false continues to suppress HDF5. For openPMD HDF5, reject an explicit conflict with false. Allow BP5 with false by moving phase-space gating to a single format-aware predicate at every setup, write and close site. Leave other HDF5 gates intact. Report unsupported builds collectively before tracking. Never substitute a different output format.

**IPPL owns the transport.** The current [backend](https://github.com/IPPL-framework/ippl/blob/018e546474d776bf58f911646298ce5629b2c217/src/Stream/IO/OpenPMD/OpenPMD.cpp) already handles MPI chunk offsets, staged writes, position offsets, units and both file patterns. Configure its existing writer as follows, with a fresh directory per container and segment.

```cpp
ippl::IOOptions options;
options.directory = segmentDirectory;
options.backend = ippl::IOBackend::OpenPMD;
options.openPMD.backend = useBP5 ? ippl::OpenPMDBackend::BP5
                                 : ippl::OpenPMDBackend::HDF5;
options.timeUnitSI = 1.0;
ippl::IOWriter writer(options, comm);
auto& particles = writer.addParticles("beam", pc, {1.0});
```

This fragment shows configuration only. Bind the records below once and write collectively on the container communicator. Use a stable species name and store the physical species and container identity separately. Skip a globally empty container. Ranks with zero local particles must still participate when another rank has rows.

Two IPPL details need attention before release.

1. [IOWriter::write](https://github.com/IPPL-framework/ippl/blob/018e546474d776bf58f911646298ce5629b2c217/src/Stream/IO/IO.cpp) currently restricts custom attributes to standalone H5hut files. Add typed series and iteration attributes for openPMD with collective agreement on names, types and values. Protect reserved attributes. Round-trip through IPPL and an independent openPMD reader. Keep OPALX names out of IPPL.
2. [IOWriter::addParticles](https://github.com/IPPL-framework/ippl/blob/018e546474d776bf58f911646298ce5629b2c217/src/Stream/IO/IOWriter.h) binds the native ID type. Check the emitted type and ID lifetime. Support checked unsigned export if necessary. IPPL already has a UINT64 storage type. Preserve signed legacy IDs unchanged in legacy output.

## Phase-space contract

Use the [OPALX particle schema](../../../opalx-manual/reference/file-formats.qmd) as the comparison baseline. Publish the OPALX schema version, stored tracking axes, reference state and unit conventions alongside the series.

| OPALX value | Proposed openPMD record or attribute | Validation |
|---|---|---|
| x, y, z | position/{x,y,z} in m and constant zero positionOffset | Reconstruct position from both terms. Keep the tracking frame. |
| px, py, pz | momentum/{x,y,z} with dimensions kg m/s | For stored u = p/(m₀c), use unitSI = m₀c with physical rest mass in kg and c in m/s. If the scale varies by row, convert per row. Never use the container total MASS. |
| q | opalxMacroCharge in C | Preserve the signed shared or individual macroparticle charge. Compare each row and the sum. |
| id | id as UInt64 when valid | Verify nonnegative values, uniqueness across species and no reuse. Otherwise preserve signed opalxParticleId and omit the optional standard id until a stable mapping exists. |
| bin, sp, rank | opalxBin, opalxSpeciesId, optional opalxRank | Integer equality. Rank describes the writer at this iteration. |
| pol, E, B | opalxPolarization, opalxE, opalxB | Dimensionless, V/m and T respectively. Preserve optional availability and label stored force-equivalent samples. |
| Step, GlobalTrackStep, TIME | iteration index, opalxGlobalTrackStep, time in s | Use increasing dump indices, the integration step magnitude in s for dt and a separate tracking direction. Verify sample offsets. |
| SPOS, RefPartR, RefPartP, reference fields | OPALX iteration attributes with explicit units | Path and position in m, normalized reference momentum, B in T. Convert reference E from MV/m to V/m. |

Use the actual reference transform if available. The legacy angle slot alone cannot establish lab coordinates. Carry over existing beam moments as documented iteration attributes using the values already computed. Do not introduce another reduction. Distinguish container totals from physical species properties.

For a known physical charge q₀, a candidate weight is q_macro/q₀. Validate the interpretation against OPALX initialization, including nonuniform masses, before exposing standard weighting, charge and mass. Inferring weights from the elementary charge alone fails for multiply charged ions and neutral particles. Until validated, analyses requiring those records are outside the supported profile.

## Restart and data management

Use `<container-stem>.openpmd/segment_0000/data_%T.h5` or the BP5 equivalent. IPPL creates a series and guards against directory reuse. Its standalone rewind belongs to H5Part. Never enable overwrite to resume a run.

On restart, open a fresh segment. Record the parent segment, checkpoint time, direction and last retained parent dump in a small manifest. Apply the same boundary rule as the existing rewind, including its floating-point tolerance. A reader following the manifest sees the retained prefix and the new branch. A generic reader opening the old segment still sees its superseded tail. Document this limitation and provide an analysis example. Reject ambiguous continuation until the manifest is implemented. Preserve IPPL's series descriptor files for IOReader. Test external readers directly on the data pattern without relying on those files.

## Delivery and acceptance

1. Build IPPL with `IPPL_ENABLE_OPENPMD=ON` and `-DIPPL_OPENPMD_BACKENDS="HDF5;ADIOS2"` for full coverage. Keep H5hut enabled for existing paths. Also test the default build with openPMD disabled and a build with only the HDF5 openPMD backend.
2. Test IPPL metadata, IDs, constant components and collective failure handling. Implement OPALX selection and the HDF5 series first. Compare with existing output from the same generated beam. Keep the default schema regression unchanged.
3. Reuse that fixture for BP5 and restart segments. On 1, 2 and 4 MPI ranks cover uneven ownership, an empty rank, a globally empty container, migration, different container cadences, optional samples and nonuniform charge. Generate all inputs in each test and keep each unit test under 20 seconds.
4. Read independently using Python openPMD-api. Match by container and persistent ID. Require exact integer and unchanged raw-array equality. Check converted values against an independent SI calculation with a justified rounding bound. Verify forward and backward restart boundaries and changed MPI counts. Exercise a downstream viewer with the supported records.
5. Before recommending a backend for CSCS, measure maximum rank write and close time, bytes, file count, host staging memory and device transfers for the same dumps on each system. File-based encoding multiplies filesystem entries by containers and snapshots. No performance advantage is assumed.

The first release would change diagnostic serialization only. It would introduce no new tracking equations, solver tolerances or particle reductions. General third-party beam import, simultaneous dual output, live streaming and a portable restart format require separate designs.
