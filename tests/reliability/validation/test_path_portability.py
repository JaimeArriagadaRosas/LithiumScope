from lithiumscope.tools.inspection.portability import scan_text


def test_regex_detector_patterns_remain_reviewable_without_false_errors():
    source = '''import re
PATTERN = re.compile(r"file:/+[^\\s]+")
PATH = "D:/private/input.csv"
'''
    hits = scan_text("src/example.py", source)
    assert any(row["line"] == 2 and row["context"] == "regex_pattern"
               and row["severity"] == "warning" for row in hits)
    assert any(row["line"] == 3 and row["severity"] == "error"
               and row["kind"] == "windows_absolute" for row in hits)


def test_actual_operational_file_uri_still_fails():
    hits = scan_text("scripts/example.py", 'PATH = "file:///private/input.csv"')
    assert any(row["severity"] == "error" for row in hits)
