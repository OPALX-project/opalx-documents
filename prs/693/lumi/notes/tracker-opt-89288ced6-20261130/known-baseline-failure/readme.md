The full `TestCyclotronProbe` suite was first run without filtering, with
profiling off and on, at 1, 2 and 4 MPI ranks. All six launches fail only
`ClippedCrossingsAdvanceHistoryWithoutConsumingPassages`; their original logs
and results are retained here.

The test and both scalar crossing headers are byte-identical to the frozen
scratch-reuse baseline (`source-identity.json`). The failed scalar call does
not enter any newly instrumented function. At its final crossing, endpoints
have x=-1/+1 and px=-1/+1. Linear interpolation at x=0 gives px=0, and the
existing directed observer requires strictly positive normal momentum. It
returns Advanced whereas the fixture expects Crossing. No numerical tolerance,
probe physics or user-owned test was modified to make this pass.

The subsequent local/HIP instrumentation gate explicitly excludes only this
one baseline failure. All remaining 13 probe tests, new timer tests, field,
aperture and FFT tests run at each stated rank/mode. The actual CLI tracker
checks also require real PROBE crossing records, retained particles and real
MONITOR records when present. Report the filtered gate accurately; do not
describe the full unfiltered probe suite as passing.
