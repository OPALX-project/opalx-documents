"""Create the final timing comparison from saved CTest/JUnit evidence."""

import json
from pathlib import Path
import re
import xml.etree.ElementTree as ET

import pandas as pd

BASE = Path(__file__).resolve().parent
selection = json.loads((BASE / "selection-final59.json").read_text())
summary, frames = {}, []
for config in ("release", "debug"):
    xml = ET.parse(BASE / f"{config}-final59.xml").getroot()
    cases = xml.findall("testcase")
    assert int(xml.attrib["tests"]) == 59 and int(xml.attrib["failures"]) == 0
    assert int(xml.attrib["skipped"]) == 0
    assert sorted(c.attrib["name"] for c in cases) == sorted(selection[config])
    assert all(c.attrib["status"] == "run" and c.find("failure") is None for c in cases)
    inventory = json.loads((BASE / f"{config}-inventory-final59.json").read_text())
    tests = {t["name"]: t for t in inventory["tests"]}
    rows = []
    for case in cases:
        test = tests[case.attrib["name"]]
        command = test["command"]
        ranks = int(command[command.index("-n") + 1])
        properties = {p["name"]: p["value"] for p in test["properties"]}
        rows.append({"test": case.attrib["name"], "ranks": ranks,
                     "cpu_slots": int(properties.get("PROCESSORS", 1)),
                     config: float(case.attrib["time"])})
    frame = pd.DataFrame(rows)
    assert frame[config].max() < 30
    frames.append(frame)
    log = (BASE / f"{config}-final59.log").read_text()
    wall = float(re.search(r"Total Test time \(real\) =\s+([0-9.]+)", log).group(1))
    detail = (BASE / f"{config}-final59-LastTest.log").read_text()
    skips = sorted(set(re.findall(r"\[  SKIPPED \] ([A-Za-z_][A-Za-z_0-9]*\.[A-Za-z_0-9]+)", detail)))
    summary[config] = {
        "passed_targets": len(cases), "two_rank_targets": int((frame["ranks"] == 2).sum()),
        "wall_seconds": wall, "maximum_target_seconds": float(frame[config].max()),
        "slowest_target": frame.loc[frame[config].idxmax(), "test"],
        "all_targets_below_30_seconds": True, "conditional_gtest_skips": skips,
    }

assert summary["release"]["conditional_gtest_skips"] == summary["debug"]["conditional_gtest_skips"]
table = frames[0].merge(frames[1], on=["test", "ranks", "cpu_slots"], validate="one_to_one")
old = pd.read_csv(BASE.parent / "test-timing-20261130" / "timings.csv")
old = old.rename(columns={"release": "before_release", "debug": "before_debug"})
table = table.merge(old, on=["test", "ranks"], how="left", validate="one_to_one")
table = table.sort_values(["debug", "test"], ascending=[False, True])
table.to_csv(BASE / "timings.csv", index=False, float_format="%.5f")
(BASE / "validation.json").write_text(json.dumps(summary, indent=2) + "\n")

lines = ["# MATCH timing results", "", "All 59 selected targets passed in Release and Debug, including 24 two-rank targets in each configuration.",
         "Every target completed below 30 seconds. The previous 47 targets remain registered; 12 independent DBA study targets were added.",
         "", "Configurations ran sequentially on the existing Clang 21.1.8/OpenMP toolchain with `OMP_NUM_THREADS=2 OMP_PROC_BIND=false ctest -j 8`.",
         "Heavy targets now reserve two CTest CPU slots per rank to prevent oversubscription. MPI launch commands, ranks, numerical tolerances and timeout properties are unchanged.",
         "Times are wall seconds under this scheduling, including process/MPI startup; CUDA/HIP/backend timing remains for CI.", ""]
for config, result in summary.items():
    lines.append(f"- {config.title()}: total {result['wall_seconds']:.2f} s; slowest target {result['maximum_target_seconds']:.2f} s.")
lines += ["- One existing conditional GTest skip remains: `OrbitThreaderTest.Cyclotron72ClosedOrbitBenchmark`. No CTest targets or new cases were skipped.",
          "", "## All selected targets", "", "| Target | Ranks | CPU slots | Previous Debug [s] | Debug [s] | Release [s] |", "| --- | ---: | ---: | ---: | ---: | ---: |"]
for row in table.itertuples(index=False):
    before = f"{row.before_debug:.2f}" if pd.notna(row.before_debug) else "new study"
    lines.append(f"| `{row.test}` | {row.ranks} | {row.cpu_slots} | {before} | {row.debug:.2f} | {row.release:.2f} |")
lines += ["", "The DBA aggregate is now partitioned, so its shorter individual time is not a standalone production-speedup claim.",
          "`registration-audit-final59.json` verifies one execution per case per rank configuration and unchanged MPI commands.",
          "`coverage-audit-final59.json` verifies all original cases/assertions and NEAR/inequality thresholds are retained.", ""]
(BASE / "TIMINGS.md").write_text("\n".join(lines))
print(json.dumps(summary, indent=2))
print(table[table["test"].str.match(r"TestMatchCmdKv_.*|TestDbaKvSpaceCharge(MPI)?$")].to_string(index=False))
