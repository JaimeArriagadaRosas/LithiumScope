"""Consolidated historical evidence preserves exact CSV bytes."""
from hashlib import sha256

import pytest
from openpyxl import load_workbook

from lithiumscope.tools.inspection.development.parity_evidence import _write_workbook, restore_table


def test_workbook_preserves_csv_precision_and_strings(tmp_path):
    source = tmp_path / "original"
    source.mkdir()
    raw = b'id,value,empty,formula\r\n0001,0.12345678901234567890,,=1+1\r\n'
    (source / "table.csv").write_bytes(raw)
    destination = tmp_path / "comparison.xlsx"
    hashes = _write_workbook(source, destination, {"Table": "table.csv"})
    assert hashes["table.csv"] == sha256(raw).hexdigest()
    assert restore_table(destination, "Table", hashes["table.csv"]) == raw
    book = load_workbook(destination)
    assert book["Table"]["D2"].data_type == "s"
    book["Table"]["B2"] = "0.1"
    book.save(destination)
    with pytest.raises(ValueError, match="digest mismatch"):
        restore_table(destination, "Table", hashes["table.csv"])
