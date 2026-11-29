import json
from lithiumscope.results.validation_storage import (
    find_run, latest_summary, profile, rebuild_indexes, run_directory, selection_scope,
)


def record(root, scope, identity, state, args):
    folder = run_directory(root, scope, identity)
    folder.mkdir(parents=True)
    p = folder / "summary.json"
    p.write_text(json.dumps({"run_id": identity, "state": state, "arguments": args,
                             "result_scope": scope, "counts": {"tests": 1}}))
    return p


def test_scope_and_lookup(tmp_path):
    complete = record(tmp_path, "validation", "001", "passed", ["-q", "tests"])
    focused = record(tmp_path, "focused", "002", "passed", ["-q", "tests/unit"])
    assert selection_scope(["-q", "tests", "--cov=lithiumscope"]) == "validation"
    assert selection_scope(["-q", "tests", "-k", "test_x"]) == "focused"
    assert latest_summary(tmp_path) == complete
    assert find_run(tmp_path, "002") == focused.parent
    rebuild_indexes(tmp_path)
    index = json.loads((complete.parents[2] / "index.json").read_text())
    assert index["latest"] == "001"
    assert index["latest_passed"] == "001"


def test_profile_distinguishes_coverage_and_filter():
    base = {"arguments": ["-q", "tests"], "preflight_requested": True}
    assert profile(base) != profile({**base, "coverage_requested": True})
    assert profile(base) != profile({**base, "arguments": ["-q", "tests", "-k", "x"]})
