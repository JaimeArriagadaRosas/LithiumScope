"""Read-only privacy screening. Report categories and locations, never matched values."""
from __future__ import annotations

from collections import Counter
from pathlib import Path, PurePosixPath
import re
from zipfile import ZipFile

from lithiumscope.core.reproducibility.hashing import file_sha256
from lithiumscope.results.packaging.review.inventory import reparse, operational_source

LIMIT = 16 * 1024 * 1024
TEXT = {".json", ".jsonl", ".yaml", ".yml", ".csv", ".tsv", ".txt", ".log", ".md",
        ".html", ".xml", ".py", ".toml", ".ini", ".cff", ".svg", ".css", ".js",
        ".sh", ".ps1", ".bat", ".cmd"}
ZIP = {".zip", ".xlsx", ".docx", ".pptx"}
RULES = {
    "windows_absolute": re.compile(r"(?<![\w])(?:[a-zA-Z]:[\\/]+)[^\s\"'<>]+"),
    "network_path": re.compile(r"(?<![\\:/])\\{2,}[^\\\s\"']+[\\]+[^\\\s\"']+"),
    "unix_local_path": re.compile(r"(?<![\w:/])/(?:home|Users|mnt|tmp|var/tmp|opt|private|root|media|Volumes|workspace|srv)/[^\s\"'<>]+"),
    "file_uri": re.compile(r"file:/+[^\s\"'<>]+", re.I),
    "private_identity_field": re.compile(r"""["'](?:hostname|username|user_name|computer_name)["']\s*:\s*["'][^"']+["']""", re.I),
    "credential_field": re.compile(r"""(?:api[_-]?key|access[_-]?token|client[_-]?secret|password|authorization)\s*["']?\s*[:=]\s*["']?[A-Za-z0-9_./+=-]{12,}""", re.I),
    "private_key": re.compile(r"-----BEGIN (?:[A-Z]+ )*PRIVATE KEY-----"),
}


def inspect_text(text):
    """Return rule counts and first line only; never include matched substrings."""
    output = []
    for name, rule in RULES.items():
        matches = list(rule.finditer(text))
        if matches:
            output.append({"kind": name, "count": len(matches),
                           "first_line": text.count("\n", 0, matches[0].start()) + 1})
    return output


def _decode(raw):
    return raw.decode("utf-16" if raw.startswith((b"\xff\xfe", b"\xfe\xff")) else "utf-8-sig")


def _zip_findings(path):
    hits, incomplete = [], False
    with ZipFile(path) as bundle:
        members = bundle.infolist()
        if len(members) > 10000 or sum(item.file_size for item in members) > LIMIT:
            return [], "archive_limit"
        for number, item in enumerate(members, 1):
            if item.is_dir():
                continue
            # The member name may itself contain private data. Report its ordinal.
            hits.extend({**hit, "location": f"member:{number}:name"}
                        for hit in inspect_text(item.filename))
            suffix = PurePosixPath(item.filename).suffix.lower()
            if suffix in TEXT:
                try:
                    hits.extend({**hit, "location": f"member:{number}:content"}
                                for hit in inspect_text(_decode(bundle.read(item))))
                except (UnicodeError, OSError, RuntimeError):
                    incomplete = True
            else:
                incomplete = True
    return hits, "partial_archive" if incomplete else "screened_text_archive"


def _pdf_findings(path):
    try:
        from pypdf import PdfReader
    except ImportError:
        return [], "pdf_parser_unavailable"
    reader = PdfReader(path)
    if reader.is_encrypted or len(reader.pages) > 300:
        return [], "pdf_not_screened"
    hits = [{**hit, "location": "metadata"} for hit in inspect_text(str(reader.metadata or {}))]
    for number, page in enumerate(reader.pages, 1):
        hits.extend({**hit, "location": f"page:{number}"}
                    for hit in inspect_text(page.extract_text() or ""))
    # Embedded attachments, scanned pixels and arbitrary binary streams are not certified.
    return hits, "partial_pdf"


def inspect_file(path, *, limit=LIMIT):
    """Bounded inspection; opaque binary files are never deserialized."""
    path = Path(path)
    try:
        if reparse(path) or not path.is_file():
            return [], "unsafe_or_missing"
        if path.stat().st_size > limit:
            return [], "size_limit"
        suffix = path.suffix.lower()
        if suffix in TEXT or re.search(r"\.log\.\d+$", path.name):
            return [{**hit, "location": "content"} for hit in inspect_text(_decode(path.read_bytes()))], "screened_text"
        if suffix in ZIP:
            return _zip_findings(path)
        if suffix == ".pdf":
            return _pdf_findings(path)
        return [], "opaque_not_screened"
    except Exception:
        # No exception text: parser errors can include private paths or secrets.
        return [], "unreadable"


def screen_inventory(root, rows):
    findings, statuses = [], []
    for row in rows:
        name = row["path"]
        path = root / name
        if row["hash_state"] != "verified":
            hits, state = [], "inventory_not_verified"
        else:
            try:
                hits, state = inspect_file(path)
                if reparse(path) or file_sha256(path) != row["sha256"]:
                    hits, state = [], "changed_during_screen"
            except OSError:
                hits, state = [], "changed_during_screen"
        # Relative names can also expose identifiers; suppress suspicious names.
        safe = name if not inspect_text(name) else "<redacted-relative-name>"
        findings.extend({"path": safe, **hit} for hit in hits)
        statuses.append({"path": safe, "state": state, "findings": len(hits)})
        row["privacy_state"] = "findings" if hits else state
    summary = {"scope": "bounded_heuristic_screen_not_certification",
               "source_files_with_findings": len({r["path"] for r in findings if operational_source(r["path"]) and not r["path"].startswith("tests/")}),
               "files": len(statuses), "files_with_findings": sum(bool(r["findings"]) for r in statuses),
               "states": dict(Counter(r["state"] for r in statuses)),
               "finding_categories": dict(Counter(r["kind"] for r in findings)),
               "publication_authorized": False, "coverage": statuses}
    return findings, summary
