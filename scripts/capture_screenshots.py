#!/usr/bin/env python3
"""
Screenshot capture for the MCP Weather Server documentation
Author: Cavin Otieno
License: MIT

Drives a real browser against a live deployment and writes the images used in
the README. Each capture proves that a specific part of the interface works:
the live tool catalogue, a real tool execution, the raw request console and
the responsive layout.

Usage:
    python scripts/capture_screenshots.py --url https://example.com --out docs/screenshots
"""

import argparse
import pathlib
import sys

from playwright.sync_api import sync_playwright

DESKTOP = {"width": 1440, "height": 900}
MOBILE = {"width": 414, "height": 896}


def capture(url: str, out_dir: pathlib.Path, prefix: str) -> list:
    """Capture the documentation screenshots for one deployment."""
    out_dir.mkdir(parents=True, exist_ok=True)
    written = []

    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(args=["--no-sandbox"])
        page = browser.new_page(viewport=DESKTOP, device_scale_factor=2)
        page.goto(url, wait_until="networkidle", timeout=60000)
        page.wait_for_selector(".tool", timeout=30000)

        # 1. Hero and live status
        page.screenshot(path=str(out_dir / f"{prefix}01-hero.png"))
        written.append(f"{prefix}01-hero.png")

        # 2. Tool catalogue loaded from the live API
        page.locator("#tools").scroll_into_view_if_needed()
        page.wait_for_timeout(600)
        page.locator("#tool-grid").screenshot(path=str(out_dir / f"{prefix}02-tool-catalogue.png"))
        written.append(f"{prefix}02-tool-catalogue.png")

        # 3. A real tool execution with the response inspector visible
        card = page.locator('.tool[data-tool-name="calculate"]')
        card.scroll_into_view_if_needed()
        card.locator('input[data-param="expression"]').fill("(128 * 4) + 96")
        card.locator("button.run").click()
        page.wait_for_timeout(1500)
        page.locator("#console").scroll_into_view_if_needed()
        page.wait_for_timeout(400)
        page.locator(".out").screenshot(path=str(out_dir / f"{prefix}03-execution.png"))
        written.append(f"{prefix}03-execution.png")

        # 4. Raw request console
        page.locator("#raw").scroll_into_view_if_needed()
        page.wait_for_timeout(400)
        page.locator("#raw").screenshot(path=str(out_dir / f"{prefix}04-raw-console.png"))
        written.append(f"{prefix}04-raw-console.png")

        # 5. Full page
        page.screenshot(path=str(out_dir / f"{prefix}05-full-page.png"), full_page=True)
        written.append(f"{prefix}05-full-page.png")

        # 6. Light theme
        page.locator("#theme-toggle").click()
        page.wait_for_timeout(700)
        page.locator("#tools").scroll_into_view_if_needed()
        page.wait_for_timeout(400)
        page.locator("#tool-grid").screenshot(path=str(out_dir / f"{prefix}06-light-theme.png"))
        written.append(f"{prefix}06-light-theme.png")
        page.locator("#theme-toggle").click()
        page.wait_for_timeout(400)

        # 7. Responsive layout
        mobile = browser.new_page(viewport=MOBILE, device_scale_factor=2)
        mobile.goto(url, wait_until="networkidle", timeout=60000)
        mobile.wait_for_selector(".tool", timeout=30000)
        mobile.wait_for_timeout(600)
        mobile.screenshot(path=str(out_dir / f"{prefix}07-mobile.png"))
        written.append(f"{prefix}07-mobile.png")
        mobile.close()

        browser.close()

    return written


def main() -> int:
    parser = argparse.ArgumentParser(description="Capture README screenshots for the MCP Weather Server.")
    parser.add_argument("--url", required=True, help="Base URL of the deployment to capture.")
    parser.add_argument("--out", default="docs/screenshots", help="Output directory.")
    parser.add_argument("--prefix", default="", help="Prefix for the generated file names.")
    args = parser.parse_args()

    written = capture(args.url, pathlib.Path(args.out), args.prefix)
    for name in written:
        print(f"captured {name}")
    return 0


if __name__ == "__main__":
    sys.exit(main())