#!/usr/bin/env python3
"""Local visibility console.

Run with:
    python3 visibility_console.py
Then open:
    http://localhost:8140/
"""

from __future__ import annotations

import html
import importlib
import os
import re
import subprocess
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from urllib.parse import parse_qs

import content

ROOT = Path(__file__).resolve().parent
CONTENT_FILE = ROOT / "content.py"
PORT = int(os.environ.get("VISIBILITY_PORT", "8140"))

START_MARKER = "# PAGE_VISIBILITY_START"
END_MARKER = "# PAGE_VISIBILITY_END"


def current_content_module():
    """Reload content.py so each request reflects the latest saved config."""
    return importlib.reload(content)


def normalized_visibility(content_module) -> dict[str, str]:
    states = dict(content_module.PAGE_VISIBILITY)
    for page in content_module.inventory_pages():
        slug = page["slug"]
        state = states.get(slug, content_module.VISIBLE)
        if state not in content_module.VISIBILITY_STATES:
            state = content_module.VISIBLE
        states[slug] = state
    return states


def serialize_visibility(states: dict[str, str]) -> str:
    lines = ["PAGE_VISIBILITY = {"]
    for slug in sorted(states):
        lines.append(f'    "{slug}": "{states[slug]}",')
    lines.append("}")
    return "\n".join(lines)


def persist_visibility(states: dict[str, str]) -> None:
    text = CONTENT_FILE.read_text(encoding="utf-8")
    replacement = (
        f"{START_MARKER}\n"
        f"{serialize_visibility(states)}\n"
        f"{END_MARKER}"
    )
    pattern = re.compile(rf"{re.escape(START_MARKER)}[\s\S]*?{re.escape(END_MARKER)}")
    if not pattern.search(text):
        raise RuntimeError("Visibility marker block not found in content.py")
    updated = pattern.sub(replacement, text, count=1)
    CONTENT_FILE.write_text(updated, encoding="utf-8")


def build_html(message: str = "", states_override: dict[str, str] | None = None) -> str:
    content_module = current_content_module()
    pages = content_module.inventory_pages()
    states = normalized_visibility(content_module)
    if states_override:
        states.update(states_override)

    notice = ""
    if message:
        notice = f'<p class="notice">{html.escape(message)}</p>'

    rows = []
    for page in pages:
        slug = page["slug"]
        label = html.escape(page["label"])
        kind = html.escape(page["kind"])
        target = html.escape(page["target"])
        state = states[slug]

        options = []
        for value, text in [
            (content_module.VISIBLE, "Visible (homepage + navigation)"),
            (content_module.HOMEPAGE_HIDDEN, "Hide from homepage only"),
            (content_module.HIDDEN, "Hide from homepage + navigation"),
        ]:
            selected = " selected" if value == state else ""
            options.append(f'<option value="{value}"{selected}>{text}</option>')

        rows.append(
            "<tr>"
            f"<td><strong>{label}</strong><div class=\"meta\">/{target}</div></td>"
            f"<td>{kind}</td>"
            f"<td><select name=\"state__{slug}\">{''.join(options)}</select></td>"
            "</tr>"
        )

    return f"""<!doctype html>
<html lang=\"en\">
<head>
  <meta charset=\"utf-8\">
  <meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">
  <title>Page Visibility Console</title>
  <style>
    :root {{ color-scheme: light; }}
    body {{ margin: 0; font: 16px/1.4 -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif; background: #f8fafc; color: #0f172a; }}
    main {{ max-width: 1060px; margin: 24px auto; padding: 0 16px 40px; }}
    h1 {{ margin: 0 0 8px; font-size: 28px; }}
    p {{ margin: 6px 0 14px; }}
    .notice {{ background: #d1fae5; color: #065f46; border: 1px solid #86efac; border-radius: 8px; padding: 10px 12px; }}
    table {{ width: 100%; border-collapse: collapse; background: #fff; border: 1px solid #dbe3ef; border-radius: 10px; overflow: hidden; }}
    th, td {{ padding: 10px 12px; border-bottom: 1px solid #e6edf6; text-align: left; vertical-align: top; }}
    th {{ background: #f1f5f9; font-size: 13px; text-transform: uppercase; letter-spacing: .04em; }}
    tr:last-child td {{ border-bottom: 0; }}
    .meta {{ font-size: 12px; color: #64748b; margin-top: 2px; }}
    select {{ width: 100%; max-width: 340px; border: 1px solid #cbd5e1; border-radius: 8px; padding: 6px 8px; background: #fff; }}
    .actions {{ margin-top: 14px; display: flex; gap: 10px; flex-wrap: wrap; }}
    button {{ border: 0; border-radius: 9px; padding: 10px 14px; background: #0f172a; color: #fff; font-weight: 600; cursor: pointer; }}
    a.button {{ display: inline-block; border-radius: 9px; padding: 10px 14px; background: #dbe4f3; color: #0f172a; text-decoration: none; font-weight: 600; }}
    @media (max-width: 760px) {{
      table, thead, tbody, tr, td, th {{ display: block; }}
      thead {{ display: none; }}
      td {{ border-bottom: 0; padding-top: 6px; padding-bottom: 6px; }}
      tr {{ border-bottom: 1px solid #e6edf6; padding: 8px 0; }}
      tr:last-child {{ border-bottom: 0; }}
      select {{ max-width: none; }}
    }}
  </style>
</head>
<body>
  <main>
    <h1>Page Visibility Console</h1>
    <p>This console updates visibility states in content.py and rebuilds the site.</p>
    {notice}
    <form method=\"post\" action=\"/save\">
      <table>
        <thead><tr><th>Page</th><th>Type</th><th>Visibility</th></tr></thead>
        <tbody>{''.join(rows)}</tbody>
      </table>
      <div class=\"actions\">
        <button type=\"submit\">Save + Rebuild</button>
        <a class=\"button\" href=\"/\">Refresh</a>
      </div>
    </form>
  </main>
</body>
</html>
"""


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path != "/":
            self.send_error(HTTPStatus.NOT_FOUND)
            return
        body = build_html()
        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(body.encode("utf-8"))

    def do_POST(self):
        if self.path != "/save":
            self.send_error(HTTPStatus.NOT_FOUND)
            return

        content_module = current_content_module()
        length = int(self.headers.get("Content-Length", "0"))
        raw = self.rfile.read(length).decode("utf-8")
        form = parse_qs(raw, keep_blank_values=True)

        states = normalized_visibility(content_module)
        for key, values in form.items():
            if not key.startswith("state__"):
                continue
            slug = key.split("state__", 1)[1]
            value = values[0] if values else content_module.VISIBLE
            if value not in content_module.VISIBILITY_STATES:
                value = content_module.VISIBLE
            states[slug] = value

        message = ""
        try:
            persist_visibility(states)
            subprocess.run(["python3", "build.py"], cwd=ROOT, check=True)
            subprocess.run(["python3", "generate_insights.py"], cwd=ROOT, check=True)
            message = "Saved visibility and rebuilt site output."
        except Exception as exc:  # noqa: BLE001
            message = f"Save failed: {exc}"

        body = build_html(message, states_override=states)
        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(body.encode("utf-8"))


def main():
    print(f"Visibility console: http://localhost:{PORT}")
    server = HTTPServer(("127.0.0.1", PORT), Handler)
    server.serve_forever()


if __name__ == "__main__":
    main()
