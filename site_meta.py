#!/usr/bin/env python3
"""Generate root SEO files for the static site."""

from __future__ import annotations

from pathlib import Path
from xml.sax.saxutils import escape

import content

ROOT = Path(__file__).resolve().parent
SITE_URL = "https://www.ryanfilgas.com"


def _site_path(url_path: str) -> str:
    if url_path == "/":
        return SITE_URL
    return f"{SITE_URL}/{url_path.lstrip('/')}"


def _discover_paths() -> list[str]:
    paths = ["narrative-portraiture/"]
    paths.extend(content.page_target(slug) for slug in content.GALLERIES if slug != "narrative-portraiture")
    paths.extend(content.page_target(slug) for slug in content.TEXT_PAGES)
    paths.append("insights/")
    paths.extend(
        path.relative_to(ROOT).as_posix()
        for path in sorted((ROOT / "insights").glob("*/*/*/*.html"))
        if path.name != "index.html"
    )
    paths.extend(path.relative_to(ROOT).as_posix() for path in sorted((ROOT / "insights" / "tag").glob("*.html")))
    return list(dict.fromkeys(paths))


def write_site_meta() -> None:
    urls = "\n".join(
        f"  <url><loc>{escape(_site_path(path))}</loc></url>" for path in _discover_paths()
    )
    sitemap = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        f"{urls}\n"
        "</urlset>\n"
    )
    (ROOT / "sitemap.xml").write_text(sitemap, encoding="utf-8")
    (ROOT / "robots.txt").write_text(
        "User-agent: *\nAllow: /\nSitemap: https://www.ryanfilgas.com/sitemap.xml\n",
        encoding="utf-8",
    )

