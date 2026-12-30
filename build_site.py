#!/usr/bin/env python3
"""
Static site builder for the MCP Weather Server
Author: Cavin Otieno
License: MIT

The browser interface lives in ui_template.py so that the Flask application and
the static edge deployment always ship identical markup. This script renders
that template into dist/index.html with the API origin for the static build.

Usage:
    python build_site.py                 # write dist/index.html
    python build_site.py --check         # fail if the committed file is stale
    python build_site.py --api-base URL  # point the static build at another API
"""

import argparse
import pathlib
import sys

from ui_template import API_BASE_PLACEHOLDER, UI_HTML

DEFAULT_API_BASE = "https://mcp-weather-server.vercel.app"
ROOT = pathlib.Path(__file__).resolve().parent
TARGET = ROOT / "dist" / "index.html"


def render(api_base: str = DEFAULT_API_BASE) -> str:
    """Render the shared template for a given API origin."""
    return UI_HTML.replace(API_BASE_PLACEHOLDER, api_base.rstrip("/"))


def main() -> int:
    parser = argparse.ArgumentParser(description="Build the static site for the MCP Weather Server.")
    parser.add_argument("--api-base", default=DEFAULT_API_BASE, help="API origin used by the static build.")
    parser.add_argument("--check", action="store_true", help="Verify the committed build matches the template.")
    args = parser.parse_args()

    content = render(args.api_base)

    if args.check:
        if not TARGET.exists():
            print("dist/index.html is missing. Run: python build_site.py")
            return 1
        current = TARGET.read_text(encoding="utf-8")
        if current != content:
            print("dist/index.html is out of sync with ui_template.py. Run: python build_site.py")
            return 1
        print(f"dist/index.html is in sync with ui_template.py ({len(content)} bytes)")
        return 0

    TARGET.parent.mkdir(parents=True, exist_ok=True)
    TARGET.write_text(content, encoding="utf-8")
    print(f"Wrote {TARGET} ({len(content)} bytes) for API base {args.api_base}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
