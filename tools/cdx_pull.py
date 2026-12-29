#!/usr/bin/env python3
"""Pull the Wayback Machine capture index for Martí Noticias articles.

One gzip file per CDX page, so a stopped run picks up where it left off.
Standard library only.  Usage: cdx_pull.py OUTDIR
"""
import gzip
import os
import sys
import time
import urllib.parse
import urllib.request

CDX = "https://web.archive.org/cdx/search/cdx"
# content: 2012-2016 article addresses; a: those used since. From late 2018 to 2023
# martinoticias.com redirected to radiotelevisionmarti.com (same site, same article numbers).
PREFIXES = {"content": "martinoticias.com/content/", "a": "martinoticias.com/a/",
            "rtm-a": "radiotelevisionmarti.com/a/"}
# The hosts that served the site's audio and video. Their index goes in OUTDIR/media.
MEDIA = {"audio": "ocb-audio.martinoticias.com/cu/", "audio-ns": "ocb-audio-ns.akamaized.net/cu/",
         "video": "ocb-video.martinoticias.com/", "av": "av.martinoticias.com/"}


def get(params):
    url = CDX + "?" + urllib.parse.urlencode(params)
    for attempt in range(8):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "wayback-labs-explorer"})
            with urllib.request.urlopen(req, timeout=300) as resp:
                body = resp.read()
            if body.lstrip().startswith(b"<"):
                raise ValueError("got an HTML page instead of index rows")
            return body
        except Exception as exc:  # network errors and temporary outages
            print(f"retry {attempt + 1}: {exc}", flush=True)
            time.sleep(min(30 * (attempt + 1), 180))
    raise SystemExit(f"gave up: {url}")


def main(out, prefixes=PREFIXES, mime=("filter", "mimetype:text/html")):
    os.makedirs(out, exist_ok=True)
    for name, prefix in prefixes.items():
        base = {"url": prefix, "matchType": "prefix"}
        pages = int(get({**base, "showNumPages": "true"}).strip())
        for page in range(pages):
            path = os.path.join(out, f"{name}-{page:04d}.gz")
            if os.path.exists(path):
                continue
            body = get([("url", prefix), ("matchType", "prefix"), ("page", page),
                        ("fl", "timestamp,original"), ("filter", "statuscode:200"),
                        mime, ("collapse", "urlkey")])
            with gzip.open(path + ".tmp", "wb") as fh:
                fh.write(body)
            os.replace(path + ".tmp", path)
            print(f"{name} {page + 1}/{pages}: {body.count(10)} rows", flush=True)
            time.sleep(1)
    print("done", flush=True)


if __name__ == "__main__":
    main(sys.argv[1])
    main(os.path.join(sys.argv[1], "media"), MEDIA, ("filter", "!mimetype:text/html"))
