"""Summarize the existing CTest/JUnit timing runs without rerunning tests."""

import json
import re
from pathlib import Path
import xml.etree.ElementTree as ET

import pandas as pd

BASE = Path(__file__).resolve().parent
selected = json.loads((BASE / "selection.json").read_text())
frames = []
summary = {}
for configuration in ("release", "debug"):
    xml = ET.parse(BASE / f"{configuration}.xml").getroot()
    assert int(xml.attrib["failures"]) == 0
    cases = xml.findall("testcase")
    assert sorted(c.attrib["name"] for c in cases) == sorted(selected[configuration])
    assert all(c.attrib["status"] == "run" and c.find("failure") is None for c in cases)
    inventory = json.loads((BASE / f"{configuration}-inventory.json").read_text())
    ranks = {}
    for test in inventory["tests"]:
        command = test["command"]
        ranks[test["name"]] = int(command[command.index("-n") + 1]) if "-n" in command else 1
    rows = [
        {"test": c.attrib["name"], "ranks": ranks[c.attrib["name"]], configuration: float(c.attrib["time"])}
        for c in cases
    ]
    frames.append(pd.DataFrame(rows))
    text = (BASE / f"{configuration}.log").read_text()
    elapsed = float(re.search(r"Total Test time \(real\) =\s+([0-9.]+)", text).group(1))
    detail = (BASE / f"{configuration}-LastTest.log").read_text()
    skips = sorted(set(re.findall(r"\[  SKIPPED \] ([A-Za-z_][A-Za-z_0-9]*\.[A-Za-z_0-9]+)", detail)))
    summary[configuration] = {
        "passed_targets": len(cases),
        "two_rank_targets": sum(row["ranks"] == 2 for row in rows),
        "wall_seconds": elapsed,
        "targets_over_30_seconds": [row["test"] for row in rows if row[configuration] >= 30],
        "conditional_gtest_skips": skips,
    }

table = frames[0].merge(frames[1], on=["test", "ranks"], validate="one_to_one")
table = table.sort_values(["debug", "test"], ascending=[False, True])
table.to_csv(BASE / "timings.csv", index=False, float_format="%.5f")
(BASE / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")

lines = [
    "# Local MATCH test timings",
    "",
    "Source: `/Users/adelmann/git/opalx-match`, commit `5b386eb0ad917ba61acb3f36bdaf3aaa3ec309d0`.",
    "Existing Clang 21.1.8 OpenMP builds: Release `build_openmp`, Debug `build`.",
    "Configurations ran sequentially; each CTest invocation used `-j 8`, `OMP_NUM_THREADS=2`,",
    "`OMP_PROC_BIND=false` and the existing MPI launcher. Times are wall seconds and include",
    "test-process/MPI startup and concurrent target execution; these are not isolated benchmarks.",
    "No source, numerical tolerance, timeout or launch pattern was changed.",
    "",
]
for config, result in summary.items():
    lines.append(f"- {config.title()}: {result['passed_targets']}/47 passed, {result['two_rank_targets']} two-rank targets; total {result['wall_seconds']:.2f} s; {len(result['targets_over_30_seconds'])} targets at or above 30 s.")
    for skip in result["conditional_gtest_skips"]:
        lines.append(f"  Existing conditional GTest skip: `{skip}`.")
lines += ["", "## All selected targets", "", "| CTest target | MPI ranks | Release [s] | Debug [s] | Debug below 30 s |", "| --- | ---: | ---: | ---: | :---: |"]
for row in table.itertuples(index=False):
    lines.append(f"| `{row.test}` | {row.ranks} | {row.release:.2f} | {row.debug:.2f} | {'yes' if row.debug < 30 else '**NO**'} |")
lines += ["", "Exact selection is in `selection.json`; raw timings are in `timings.csv`, JUnit XML and full LastTest logs.", ""]
(BASE / "TIMINGS.md").write_text("\n".join(lines))
print(json.dumps(summary, indent=2))
print(table.head(8).to_string(index=False))
