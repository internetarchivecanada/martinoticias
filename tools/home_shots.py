#!/usr/bin/env python3
"""Take a picture of one saved home page per year, for the "home page over the years" gallery.

Needs Playwright with Chromium, and sips (macOS) to shrink the pictures.
Usage: home_shots.py app/static/home     (skips years already there)
Run it where the Wayback Machine answers steadily; it retries a refused page five times.
"""
import os
import pathlib
import subprocess
import sys
import tempfile

from playwright.sync_api import sync_playwright

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "app"))
from homepages import HOME, home_url  # noqa: E402

out = pathlib.Path(sys.argv[1])
out.mkdir(parents=True, exist_ok=True)
with sync_playwright() as p, tempfile.TemporaryDirectory() as tmp:
    # CHROMIUM names a browser to use in place of the one Playwright downloads.
    browser = p.chromium.launch(executable_path=os.environ.get("CHROMIUM") or None)
    for ts in HOME:
        dest = out / (ts[:4] + ".jpg")
        if dest.exists():
            continue
        # if_ asks the Wayback Machine for the page without its toolbar.
        url = home_url(ts).replace("/web/%s/" % ts, "/web/%sif_/" % ts)
        for attempt in range(5):
            page = browser.new_page(viewport={"width": 1024, "height": 640})
            try:
                try:
                    page.goto(url, wait_until="load", timeout=75000)
                except Exception as exc:
                    if "ERR_" in str(exc):  # refused or dropped: wait and try again
                        raise
                page.wait_for_timeout(4000)
                png = pathlib.Path(tmp) / "shot.png"
                page.screenshot(path=str(png))
                subprocess.run(["sips", "-s", "format", "jpeg", "-s", "formatOptions", "72", "-Z", "640",
                                str(png), "--out", str(dest)], check=True, capture_output=True)
                print(ts[:4], "ok", flush=True)
                break
            except Exception as exc:
                print(ts[:4], "retry:", str(exc)[:70], flush=True)
                page.wait_for_timeout(30000)
            finally:
                page.close()
        page = browser.new_page()
        page.wait_for_timeout(5000)  # go easy on the Wayback Machine
        page.close()
    browser.close()
