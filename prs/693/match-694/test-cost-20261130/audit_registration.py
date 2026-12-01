"""Verify that the repartitioned command/DBA cases run once per rank configuration."""

from collections import Counter, defaultdict
from pathlib import Path
import fnmatch
import json
import re
import subprocess

BASE = Path(__file__).resolve().parent
OLD = BASE.parent / "test-timing-20261130"
ROOT = Path("/Users/adelmann/git/opalx-match")
original_selection = json.loads((OLD / "selection.json").read_text())["debug"]
families = {
    "Dba": "unit_tests/Algorithms/TestDbaKvSpaceCharge.cpp",
    "Match": "unit_tests/Track/TestMatchCmd.cpp",
}
cases = {}
source_audit = {}


def thresholds(source, kind):
    values = []
    for match in re.finditer(r"\b(?:EXPECT|ASSERT)_" + kind + r"\(", source):
        depth, start = 1, match.end()
        end = start
        while depth:
            if source[end] == "(":
                depth += 1
            elif source[end] == ")":
                depth -= 1
            end += 1
        values.append(re.sub(r"\s+", "", source[start:end - 1].rsplit(",", 1)[1]))
    return values


for family, file in families.items():
    old = subprocess.check_output(["git", "show", "HEAD:" + file], cwd=ROOT, text=True)
    new = (ROOT / file).read_text()
    declared = lambda source: [".".join(c) for c in re.findall(r"TEST_F\((\w+),\s*(\w+)\)", source)]
    assert set(declared(old)) <= set(declared(new))
    cases[family] = declared(new)
    assertions = lambda source: Counter(re.findall(r"\b(?:EXPECT|ASSERT)_[A-Z_]+\(", source))
    assert not assertions(old) - assertions(new)
    for kind in ("NEAR", "LT", "LE", "GT", "GE"):
        assert thresholds(old, kind) == thresholds(new, kind), (file, kind)
    source_audit[file] = {
        "old_cases": len(declared(old)), "new_cases": len(declared(new)),
        "old_assertions": sum(assertions(old).values()),
        "new_assertions": sum(assertions(new).values()),
        "near_and_inequality_bounds_unchanged": True,
    }

report, selection = {}, {}
for config in ("debug", "release"):
    inventory = json.loads((BASE / f"{config}-inventory-final59.json").read_text())
    tests = [t for t in inventory["tests"] if t["name"] in original_selection or t["name"].startswith("TestDbaKvSpaceCharge_")]
    assert len(tests) == 59
    old = {t["name"]: t for t in json.loads((OLD / f"{config}-inventory.json").read_text())["tests"]}
    covered = defaultdict(Counter)
    rank_counts = []
    for test in tests:
        command = test["command"]
        ranks = int(command[command.index("-n") + 1])
        rank_counts.append(ranks)
        properties = {p["name"]: p["value"] for p in test["properties"]}
        assert properties["TIMEOUT"] == 300
        if test["name"] in old:
            strip = lambda args: [arg for arg in args if not arg.startswith("--gtest_filter=")]
            assert strip(command) == strip(old[test["name"]]["command"]), test["name"]
        family = "Dba" if test["name"].startswith("TestDbaKv") else "Match" if test["name"].startswith("TestMatchCmd") else None
        if family is None:
            continue
        if family == "Dba" or test["name"].startswith("TestMatchCmdKv_"):
            assert properties["PROCESSORS"] == 2 * ranks
        pattern = next((a.split("=", 1)[1] for a in command if a.startswith("--gtest_filter=")), "*")
        positive, _, negative = pattern.partition("-")
        for case in cases[family]:
            included = any(fnmatch.fnmatchcase(case, p) for p in (positive or "*").split(":"))
            excluded = any(fnmatch.fnmatchcase(case, p) for p in negative.split(":") if p)
            if included and not excluded:
                covered[(family, ranks)][case] += 1
    assert len(covered) == 4
    for (family, ranks), counts in covered.items():
        assert set(counts) == set(cases[family]) and all(n == 1 for n in counts.values())
    selection[config] = [t["name"] for t in tests]
    report[config] = {
        "targets": len(tests), "two_rank_targets": rank_counts.count(2),
        "cases_per_rank_configuration": {f"{family}_{ranks}_ranks": len(counts) for (family, ranks), counts in covered.items()},
        "all_cases_run_once": True, "existing_launch_commands_unchanged": True,
        "timeouts_unchanged": True,
    }

(BASE / "registration-audit-final59.json").write_text(json.dumps(report, indent=2) + "\n")
(BASE / "coverage-audit-final59.json").write_text(json.dumps(source_audit, indent=2) + "\n")
(BASE / "selection-final59.json").write_text(json.dumps(selection, indent=2) + "\n")
print(json.dumps({"source": source_audit, "registration": report}, indent=2))
