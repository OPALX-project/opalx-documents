## CSCS CI results · 27 December 2026

**All three CSCS pipelines passed** for OPALX at [4e42a08ba](https://github.com/OPALX-project/OPALX/commit/4e42a08ba22ff3f70789ac21914f85e19f37c00b). The [CSCS configuration](https://github.com/OPALX-project/OPALX/blob/4e42a08ba22ff3f70789ac21914f85e19f37c00b/ci/cscs/common.yml#L29) selected `codex/standalone-h5part` from [IPPL #644](https://github.com/IPPL-framework/ippl/pull/644). Both builds and the regression job uploaded their artifacts on each platform.

| Platform | Debug, 1 MPI rank | Release, 1 MPI rank | Release, 4 MPI ranks | Regression checks |
| --- | ---: | ---: | ---: | ---: |
| OpenMP | [238/238](https://my.cdash.org/builds/4923934) | [238/238](https://my.cdash.org/builds/4923924) | [238/238](https://my.cdash.org/builds/4923923) | [460/460](https://amas.pages.psi.ch/opalx-regression/results/#/run/pr-718_Migrate_OPALX_HDF5_I_O_to_IPPL_and_remove_the_direct_H5hut_dependency/cpu-zen2-openmp/20261227-123230-7fa9) |
| GH200 / CUDA | [238/238](https://my.cdash.org/builds/4923972) | [238/238](https://my.cdash.org/builds/4923961) | [238/238](https://my.cdash.org/builds/4923962) | [460/460](https://amas.pages.psi.ch/opalx-regression/results/#/run/pr-718_Migrate_OPALX_HDF5_I_O_to_IPPL_and_remove_the_direct_H5hut_dependency/gpu-cuda-gh200/20261227-130125-8895) |
| MI300 / ROCm | [238/238](https://my.cdash.org/builds/4924006) | [238/238](https://my.cdash.org/builds/4923994) | [238/238](https://my.cdash.org/builds/4924003) | [460/460](https://amas.pages.psi.ch/opalx-regression/results/#/run/pr-718_Migrate_OPALX_HDF5_I_O_to_IPPL_and_remove_the_direct_H5hut_dependency/gpu-rocm-mi300/20261227-135038-bc6a) |

Each regression job also passed its separate set of 237 unit tests.

### Transient MI300 failure

On the [first MI300 run](https://amas.pages.psi.ch/opalx-regression/results/#/run/pr-718_Migrate_OPALX_HDF5_I_O_to_IPPL_and_remove_the_direct_H5hut_dependency/gpu-rocm-mi300/20261227-123402-be5b), `Drift-1-fromfile` exited with code 134 during Kokkos initialization. HIP reported `hipErrorNoDevice`. The simulation produced no values for its seven comparisons, leaving 453 of 460 checks passed.

The [MI300 rerun](https://gitlab.com/cscs-ci/ci-testing/webhook-ci/mirrors/6151408209445194/694321096757982/-/jobs/19338925349) used the same OPALX and regression-test revisions. `Drift-1-fromfile` finished in 2.57 s and passed all seven comparisons (three RMS positions, three RMS momenta and energy). This is consistent with a transient GPU visibility issue. The underlying cause remains unconfirmed.
