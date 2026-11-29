import json
from lithiumscope.results.validation_retention import plan_retirement, external_references
from lithiumscope.results.validation_storage import run_directory


def run(root, identity, state, *, scope="validation", full=True, args=None):
    p = run_directory(root, scope, identity)
    p.mkdir(parents=True)
    summary = p / "summary.json"
    code = 1 if state == "failed" else 0
    summary.write_text(json.dumps({"run_id": identity, "state": state, "result_scope": scope,
        "arguments": args or ["-q", "tests"], "git_identity_unchanged": True,
        "pytest_exit_code": code, "preflight_requested": True,
        "counts": {"tests": 1, "failures": code, "errors": 0},
        "details": {"collection": {"full_suite_verified": full}}}))
    node = "<failure/>" if state == "failed" else ""
    (p / "junit.xml").write_text(f'<testsuite><testcase classname="a" name="b">{node}</testcase></testsuite>')
    return summary


def test_equivalent_pass_retires_old_failure_and_pass(tmp_path):
    old = run(tmp_path, "001", "failed")
    passed = run(tmp_path, "002", "passed")
    latest = run(tmp_path, "003", "passed")
    assert plan_retirement(tmp_path, [old, passed, latest], "003") == {old: latest, passed: latest}


def test_incomplete_and_focused_do_not_replace_valid_full(tmp_path):
    old = run(tmp_path, "001", "passed")
    later = run(tmp_path, "002", "incomplete")
    focus = run(tmp_path, "003", "passed", scope="focused", full=False, args=["-q", "tests/unit"])
    assert plan_retirement(tmp_path, [old, later, focus], "002") == {}
    assert plan_retirement(tmp_path, [old, later, focus], "003") == {}


def test_external_reference_protects_run(tmp_path):
    old = run(tmp_path, "001", "passed")
    report = tmp_path / "docs" / "state.json"
    report.parent.mkdir()
    report.write_text(json.dumps({"run": "001"}))
    assert external_references(tmp_path, [old]) == {"001": ["docs/state.json"]}


def test_retirement_preserves_log_identity_and_receipt(tmp_path, monkeypatch):
    from lithiumscope.results import validation_retention as retention
    monkeypatch.setattr(retention, "git_tracked", lambda _: (set(), True))
    old = run(tmp_path, "001", "failed")
    latest = run(tmp_path, "002", "passed")
    op = tmp_path / "logs/sessions/session/operations/001/operation.json"
    op.parent.mkdir(parents=True)
    op.write_text(json.dumps({"run_id": "001", "state": "failed",
                              "results_path": old.parent.relative_to(tmp_path).as_posix()}))
    receipt = retention.retire(tmp_path, {old: latest}, reason="test")
    record = json.loads(receipt.read_text())
    assert not old.parent.exists()
    assert latest.is_file()
    assert record["state"] == "complete" and record["runs_removed"] == 1
    assert record["retirement"][old.parent.relative_to(tmp_path).as_posix()]["summary"]["state"] == "failed"
    operation = json.loads(op.read_text())
    assert operation["results_path"] is None
    assert operation["retired_result"]["run_id"] == "001"


def test_retained_result_reference_blocks_retirement(tmp_path):
    old = run(tmp_path, "001", "passed")
    new = run(tmp_path, "002", "passed")
    data = json.loads(new.read_text())
    data["previous_run"] = "001"
    new.write_text(json.dumps(data))
    assert external_references(tmp_path, [old]) == {"001": [new.relative_to(tmp_path).as_posix()]}
