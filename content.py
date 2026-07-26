#!/usr/bin/env python3
"""Page registry: the single place to declare pages.

To add a gallery page: drop numbered images in ``assets/<folder>/`` and add an
entry to GALLERIES. To add a text page: add an entry to TEXT_PAGES and create
``content/<slug>.html`` with a ``<main class="content-page">`` body.
See README.md for full steps.
"""

VISIBLE = "visible"
HOMEPAGE_HIDDEN = "homepage_hidden"
HIDDEN = "hidden"
VISIBILITY_STATES = (VISIBLE, HOMEPAGE_HIDDEN, HIDDEN)

# output_slug -> (short title, gallery aria-label, asset folder, is_home)
GALLERIES = {
    # "index": ("Ryan Filgas", "Narrative Portraiture", "narrative-portraiture", True),
       "narrative-portraiture": (
        "Narrative Portraiture",
        "Narrative Portraiture",
        "narrative-portraiture",
        False,
    ),
    "landscape": ("Landscape", "Landscape", "landscape", False),
    "arial-silks": ("Aerial Silks", "Aerial Silks", "arial-silks", False),
    "free-flight": ("Free Flight", "Free Flight", "free-flight", False),
    "digital-art": ("Digital Art", "Digital Art", "digital-art", False),
    "editorial-happy-hour": ("Happy Hour", "Editorial - Happy Hour", "editorial-happy-hour", False),
    "architecture-interior": ("Architecture Interiors", "Architecture Interiors", "architecture-interior", False),
    "architecture-exterior": ("Architecture Exteriors", "Architecture Exteriors", "architecture-exterior", False),
    "second-shooting-lovio-coley": ("Second Shooting - Lovio-Coley", "Second Shooting - Lovio-Coley", "second-shooting-lovio-coley", False),
    "mt-bachelor": ("Mt. Bachelor", "Mt. Bachelor", "mt-bachelor", False),
    "carsonblock": ("Carson Block", "Carson Block", "carsonblock", False),
    "scott-maria-engagement": ("Scott + Maria Engagement", "Scott + Maria Engagement", "scott-maria-engagement", False),
}

# output_slug -> (title, description). Body comes from content/<slug>.html
TEXT_PAGES = {
    "about-me-art": ("About Me (Art)", "About Ryan Filgas \u2013 photographer and digital artist in Minneapolis, MN"),
    "about-software-engineering": ("About Me (SWE)", "Ryan Filgas \u2013 software engineer"),
    "connect": ("Connect", "Get in touch with Ryan Filgas"),
}

# redirect page -> target (parent nav links on the live site)
REDIRECTS = {
    "art": "index.html",
    "work": "editorial-happy-hour/",
}

# label, page slug (slug maps to either index.html or <slug>/)
NAV_ART = [
    # ("Narrative Portraiture", "index"),
    ("Narrative Portraiture", "narrative-portraiture"),
    ("Landscape", "landscape"),
    ("Aerial Silks", "arial-silks"),
    ("Free Flight", "free-flight"),
    ("Mt. Bachelor", "mt-bachelor"),
    ("Digital Art", "digital-art"),
]

NAV_WORK = [
    ("Happy Hour", "editorial-happy-hour"),
    ("Arch-Interiors", "architecture-interior"),
    ("Arch-Exteriors", "architecture-exterior"),
    ("Second Shooting - Lovio-Coley", "second-shooting-lovio-coley"),
    ("Carson Block", "carsonblock"),
    ("Scott + Maria Engagement", "scott-maria-engagement"),
]

NAV_MAIN = [
    ("About Me (Art)", "about-me-art"),
    ("About Me (SWE)", "about-software-engineering"),
    ("Connect", "connect"),
    ("Insights", "insights"),
]

# PAGE_VISIBILITY_START
PAGE_VISIBILITY = {
    "about-me-art": "visible",
    "about-software-engineering": "visible",
    "architecture-exterior": "visible",
    "architecture-interior": "visible",
    "arial-silks": "visible",
    "art": "visible",
    "blog": "visible",
    "carsonblock": "visible",
    "connect": "visible",
    "digital-art": "visible",
    "editorial-happy-hour": "visible",
    "free-flight": "visible",
    "index": "visible",
    "insights": "visible",
    "landscape": "visible",
    "mt-bachelor": "visible",
    "narrative-portraiture": "visible",
    "scott-maria-engagement": "homepage_hidden",
    "second-shooting-lovio-coley": "homepage_hidden",
    "work": "visible",
}
# PAGE_VISIBILITY_END


def page_target(slug: str) -> str:
    # if slug == "index":
    #     return "index.html"
    if slug in {"blog", "insights"}:
        return f"{slug}/"
    return f"{slug}/"


def inventory_pages():
    pages = []
    for slug, (title, _, _, _) in GALLERIES.items():
        pages.append({"slug": slug, "label": title, "kind": "gallery", "target": page_target(slug)})
    for slug, (title, _) in TEXT_PAGES.items():
        pages.append({"slug": slug, "label": title, "kind": "text", "target": page_target(slug)})
    pages.append({"slug": "insights", "label": "Insights", "kind": "section", "target": page_target("insights")})
    pages.append({"slug": "blog", "label": "Blog", "kind": "section", "target": page_target("blog")})
    for slug in REDIRECTS:
        pages.append({"slug": slug, "label": slug.replace("-", " ").title(), "kind": "redirect", "target": page_target(slug)})
    return sorted(pages, key=lambda item: (item["kind"], item["slug"]))
