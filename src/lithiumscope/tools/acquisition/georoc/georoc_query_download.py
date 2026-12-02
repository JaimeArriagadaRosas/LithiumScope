"""Discover, normalize and verify download links in GEOROC query responses."""
from __future__ import annotations

import re
from urllib.parse import urljoin

import requests

from lithiumscope.tools.acquisition.georoc.georoc_query_export import (
    looks_downloadable,
)
from lithiumscope.tools.acquisition.georoc.georoc_query_log import (
    BoundedRunLog,
)
from lithiumscope.tools.acquisition.georoc.georoc_query_models import (
    FormParser,
)


_EXTENSIONS = (
    ".csv",
    ".txt",
    ".xlsx",
    ".xls",
    ".zip",
)


_CHECK_IE_RE = re.compile(
    r"""^javascript\s*:\s*checkIE\(\s*['"](?P<path>[^'"]+)['"]""",
    re.IGNORECASE,
)


def resolve_download_href(
    href: str,
) -> str | None:
    value = str(href).strip()
    if not value:
        return None

    if not value.lower().startswith(
        "javascript:"
    ):
        return value

    match = _CHECK_IE_RE.match(value)
    if match is None:
        return None

    return match.group("path")


def find_download_link(
    session: requests.Session,
    response: requests.Response,
    parser: FormParser,
    timeout: float,
    run_log: BoundedRunLog | None = None,
) -> requests.Response | None:
    ranked: list[tuple[int, str]] = []
    for href, text in parser.links:
        resolved = resolve_download_href(href)
        if resolved is None:
            continue
        joined = (resolved + " " + text).lower()
        score = 0
        if "download" in joined:
            score += 5
        if any(
            extension in joined
            for extension in _EXTENSIONS
        ):
            score += 4
        if "data" in joined:
            score += 1
        if score:
            ranked.append((score, resolved))

    for _, href in sorted(
        ranked,
        reverse=True,
    ):
        candidate = session.get(
            urljoin(response.url, href),
            timeout=(
                max(1.0, min(float(timeout), 30.0)),
                None,
            ),
            stream=True,
        )
        candidate.raise_for_status()
        if run_log is not None:
            run_log.event(
                "download_candidate",
                "respuesta",
                url=candidate.url,
                status=candidate.status_code,
                content_type=candidate.headers.get(
                    "content-type",
                    "",
                ),
                content_length=candidate.headers.get(
                    "content-length",
                    "",
                ),
            )
        clean_href = href.lower().split("?", 1)[0]
        extension_match = any(
            clean_href.endswith(extension)
            for extension in _EXTENSIONS
        )
        if (
            looks_downloadable(candidate)
            or extension_match
        ):
            return candidate
    return None
