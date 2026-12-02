from lithiumscope.tools.inspection.portability import scan_text


def test_regex_detector_patterns_remain_reviewable_without_false_errors():
    source = '''import re
PATTERN = re.compile(r"file:/+[^\\s]+")
PATH = "D:/private/input.csv"
'''
    hits = scan_text("src/example.py", source)
    assert any(row["line"] == 2 and row["context"] == "regex_pattern"
               and row["severity"] == "info" for row in hits)
    assert any(row["line"] == 3 and row["severity"] == "error"
               and row["kind"] == "windows_absolute" for row in hits)


def test_actual_operational_file_uri_still_fails():
    hits = scan_text("scripts/example.py", 'PATH = "file:///private/input.csv"')
    assert any(row["severity"] == "error" for row in hits)

def test_relative_globs_markup_and_interpolated_paths_are_not_fixed_roots():
    source = """paths = root.glob('*/manifest.json')
value = f'{root}/config/settings.yaml'
html = f'<p>{value}</p>'
count = f'{i}/783'
path = 'results/*/tables/*.csv'
"""
    assert not any(row["severity"] in {"error", "warning"} for row in scan_text("src/example.py", source))


def test_formatted_local_roots_and_absolute_globs_remain_errors():
    source = """path = f'/home/{user}/data'
windows = f'D:/{folder}/file'
paths = root.glob('/tmp/*.csv')
actual = root / '/results'
"""
    hits = scan_text("src/example.py", source)
    assert {row["line"] for row in hits if row["severity"] == "error"} == {1, 2, 3, 4}


def test_absolute_root_in_concatenation_is_not_a_relative_suffix():
    hits = scan_text("src/example.py", 'path = "" + "/home/person/file"')
    assert any(row["severity"] == "error" for row in hits)


def test_fixed_test_io_requires_review_but_fixtures_are_informational():
    hits = scan_text("tests/test_example.py", 'value = "D:/fixture"\nsource = Path("D:/actual/input.csv")')
    assert {row["line"]: row["severity"] for row in hits} == {1: "info", 2: "warning"}


def test_relative_json_path_does_not_mimic_unc():
    import json
    value = json.dumps({"relative_path": r"results\\scientific_simulations\\case"})
    assert scan_text("results/archive.json", value) == []


def test_real_file_uri_and_unc_are_not_hidden_by_relative_suffix():
    hits = scan_text("src/example.py", 'path = root + "file:///home/person/file"')
    assert any(row["severity"] == "error" for row in hits)
    import json
    hits = scan_text("config/paths.json", json.dumps({"path": r"\\server\share\file"}))
    assert any(row["severity"] == "error" for row in hits)
