#!/usr/bin/env python3
"""Shared HTML components for the site. Both build.py (galleries + text pages)
and generate_insights.py (blog) render through these functions so the shell,
side menu, and footer stay identical across every page.

``prefix`` is the relative path back to the site root (e.g. "" for top-level
pages, "../../../../" for a blog article under insights/YYYY/M/D/). Every asset
and nav href is prefixed with it, so the same nav works at any depth.
"""
from html import escape

import content

# ── Navigation: single source of truth for the side menu ──────────────
# Parent labels ("Art", "Work") are disclosure controls only; navigation
# happens through their child links.
SOCIAL_LINKS = [
    ("Email", "mailto:ryan@ryanfilgas.com", "email"),
    ("LinkedIn", "https://www.linkedin.com/pub/ryan-filgas/7a/650/725", "linkedin"),
    ("GitHub", "https://github.com/rfilgas", "github"),
]


def _href(target, prefix):
    if target.startswith(("http:", "https:", "mailto:", "#")):
        return target
    return prefix + target


def _visibility_state(slug, visibility):
    state = visibility.get(slug, content.VISIBLE)
    if state not in content.VISIBILITY_STATES:
        return content.VISIBLE
    return state


def _build_nav_links(nav_items, visibility):
    links = []
    for label, slug in nav_items:
        if _visibility_state(slug, visibility) != content.VISIBLE:
            continue
        links.append((label, content.page_target(slug), slug))
    return links


def navigation_groups(visibility=None):
    visibility = visibility or content.PAGE_VISIBILITY
    return {
        "art": _build_nav_links(content.NAV_ART, visibility),
        "work": _build_nav_links(content.NAV_WORK, visibility),
        "main": _build_nav_links(content.NAV_MAIN, visibility),
    }


def _link(label, target, active, prefix):
    current = ' aria-current="page"' if target == active else ""
    return f'<a href="{_href(target, prefix)}"{current}>{escape(label)}</a>'


def _submenu(label, children, active, prefix):
    if not children:
        return ""
    is_open = any(target == active for _, target in children)
    open_attr = " open" if is_open else ""
    items = "".join(
        f"<li>{_link(text, target, active, prefix)}</li>" for text, target in children
    )
    return (
        f"<li><details{open_attr}><summary>{escape(label)}</summary>"
        f"<ul>{items}</ul></details></li>"
    )


def _social_icon(kind):
    if kind == "email":
        return (
            '<svg viewBox="0 0 24 24" aria-hidden="true">'
            '<path d="M3 6h18v12H3z" fill="none" stroke="currentColor" stroke-width="1.8"/>'
            '<path d="m4 7 8 6 8-6" fill="none" stroke="currentColor" stroke-width="1.8"/>'
            "</svg>"
        )
    if kind == "linkedin":
        return (
            '<svg viewBox="0 0 24 24" aria-hidden="true">'
            '<path d="M4 9h4v11H4zM6 4.2a2.3 2.3 0 1 1 0 4.6 2.3 2.3 0 0 1 0-4.6Zm5 4.8h3.8v1.6h.1a4.1 4.1 0 0 1 3.7-2c3.9 0 4.6 2.5 4.6 5.9V20h-4v-4.9c0-1.2 0-2.8-1.8-2.8s-2 1.3-2 2.7V20h-4z" fill="currentColor"/>'
            "</svg>"
        )
    return (
        '<svg viewBox="0 0 24 24" aria-hidden="true">'
        '<path d="M12 2a10 10 0 0 0-3.2 19.5c.5.1.7-.2.7-.5v-2c-3 .7-3.6-1.2-3.6-1.2-.5-1.2-1.2-1.6-1.2-1.6-1-.6.1-.6.1-.6 1 .1 1.6 1.1 1.6 1.1 1 .1 1.8 1.4 2.6 1.8.1-.7.4-1.2.7-1.5-2.4-.3-4.9-1.2-4.9-5.4 0-1.2.4-2.2 1.1-3-.1-.3-.5-1.4.1-2.9 0 0 .9-.3 3 .9a10.3 10.3 0 0 1 5.5 0c2.1-1.2 3-.9 3-.9.6 1.5.2 2.6.1 2.9.7.8 1.1 1.8 1.1 3 0 4.2-2.5 5.1-5 5.4.4.3.8 1 .8 2.1v3.1c0 .3.2.7.8.5A10 10 0 0 0 12 2Z" fill="currentColor"/>'
        "</svg>"
    )


def header(active="", prefix="", visibility=None):
    """Site header + fixed side menu, identical on every page."""
    groups = navigation_groups(visibility)
    art = _submenu("Art", [(t, h) for t, h, _ in groups["art"]], active, prefix)
    work = _submenu("Work", [(t, h) for t, h, _ in groups["work"]], active, prefix)
    main = "".join(f"<li>{_link(t, h, active, prefix)}</li>" for t, h, _ in groups["main"])
    social = "".join(
        f'<a class="social-link" href="{_href(h, prefix)}" aria-label="{escape(t, quote=True)}"><span class="sr-only">{escape(t)}</span>{_social_icon(icon)}</a>'
        for t, h, icon in SOCIAL_LINKS
    )
    return f"""  <header class="site-header">
    <a class="logo" href="{prefix}narrative-portraiture/" aria-label="Ryan Filgas home"><img src="{prefix}assets/logo.png" alt="RYAN FILGAS"></a>
    <button class="menu-toggle" type="button" aria-expanded="false" aria-controls="site-navigation">
      <span class="menu-toggle-line"></span>
      <span class="menu-toggle-line"></span>
      <span class="menu-toggle-line"></span>
      Menu
    </button>

    <nav class="site-nav" id="site-navigation" aria-label="Main navigation">
      <ul>
        {art}
        {work}
        {main}
      </ul>
    </nav>
    <footer class="site-footer">{social}</footer>
  </header>"""


def document(*, title, description, body, active="", prefix="", title_suffix=True, visibility=None):
    """Wrap page ``body`` (everything inside <body> after the header) in the
    full HTML shell. ``body`` should be the <main>/<section> markup."""
    full_title = f"{escape(title)} | Ryan Filgas" if title_suffix else escape(title)
    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="description" content="{escape(description, quote=True)}">
  <title>{full_title}</title>
  <link rel="icon" href="{prefix}assets/favicon.svg" type="image/svg+xml">
  <link rel="stylesheet" href="{prefix}assets/site.css">
  <script src="{prefix}assets/gallery.js" defer></script>
</head>
<body>
{header(active, prefix, visibility=visibility)}
{body}
  <div class="site-copyright">© RYAN FILGAS. ALL RIGHTS RESERVED</div>
</body>
</html>
"""


def homepage_sections(prefix="", visibility=None):
    """Homepage link lists for quickly surfacing all active pages."""
    visibility = visibility or content.PAGE_VISIBILITY
    groups = navigation_groups(visibility)

    def render_group(title, items):
        filtered = []
        for label, target, slug in items:
            if slug == "index":
                continue
            if _visibility_state(slug, visibility) != content.VISIBLE:
                continue
            filtered.append((label, target))
        if not filtered:
            return ""
        links = "".join(
            f'<li><a href="{_href(target, prefix)}">{escape(label)}</a></li>' for label, target in filtered
        )
        return (
            f'<section class="home-page-group"><h2>{escape(title)}</h2>'
            f'<ul class="home-page-links">{links}</ul></section>'
        )

    art = render_group("Art", groups["art"])
    work = render_group("Work", groups["work"])
    main = render_group("More", groups["main"])

    return (
        '  <section class="home-page-sections" aria-label="Site sections">'
        f"{art}{work}{main}</section>"
    )


def gallery_main(label, photos, prefix=""):
    """Gallery grid + fullscreen (on mobile) selected photo view. ``photos``
    is a list of (src, alt)."""
    cards = []
    for i, (src, alt) in enumerate(photos):
        loading = "" if i == 0 else ' loading="lazy"'
        cards.append(
            f'      <button class="photo" type="button" data-photo="{i + 1}">'
            f'<img src="{prefix}{escape(src, quote=True)}" alt="{escape(alt, quote=True)}"{loading}></button>'
        )
    grid = "\n".join(cards)
    return f"""  <main class="gallery" aria-label="{escape(label, quote=True)}">
    <section class="gallery-selected" aria-label="Selected photo" hidden>
      <figure class="gallery-selected-image">
        <img alt="">
        <button class="gallery-selected-close" type="button" aria-label="Close" data-action="close">✕</button>
        <button class="gallery-selected-nav-zone gallery-selected-nav-zone-prev" type="button" aria-label="Previous photo" data-action="previous-photo"><span class="gallery-selected-arrow" aria-hidden="true">‹</span></button>
        <button class="gallery-selected-nav-zone gallery-selected-nav-zone-next" type="button" aria-label="Next photo" data-action="next-photo"><span class="gallery-selected-arrow" aria-hidden="true">›</span></button>
      </figure>
      <div class="gallery-selected-meta">
        <div class="gallery-selected-numbers" aria-label="Photo navigation"></div>
        <button class="gallery-thumbnails-toggle" type="button" data-action="thumbnails">show thumbnails</button>
      </div>
    </section>
    <div class="gallery-columns">
{grid}
    </div>
  </main>"""
