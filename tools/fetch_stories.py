#!/usr/bin/env python3
"""Read saved story pages from the Wayback Machine: headline, date, summary, audio and video.

Stories whose address carries no headline words come first, then the rest. Within each
group the order is shuffled (always the same way), so a part-finished run covers all years.
Results go to a SQLite file; a stopped run picks up where it left off.
Standard library only.  Usage: fetch_stories.py CDXDIR STORIES.sqlite
"""
import gzip
import hashlib
import html
import os
import re
import sqlite3
import sys
import threading
import time
import urllib.error
import urllib.request
import zlib
from concurrent.futures import ThreadPoolExecutor

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "app"))
from load import read  # noqa: E402

WORKERS = 3
INTERVAL = 2.0  # seconds between request starts: at most 30 pages a minute
MEDIA = r'https?://[^"\'<>\s\\&?]+\.'

lock = threading.Lock()
next_start = 0.0
pause_until = 0.0
refusals = 0


def wait_turn():
    global next_start
    while True:
        with lock:
            now = time.time()
            start = max(next_start, pause_until)
            if now >= start:
                next_start = now + INTERVAL
                return
        time.sleep(min(start - now, 5))


def refused(why):
    """The server says slow down: everyone waits, longer each time in a row."""
    global refusals, pause_until
    with lock:
        if time.time() < pause_until:
            return
        refusals += 1
        pause = min(120 * 2 ** (refusals - 1), 3600)
        pause_until = time.time() + pause
    print(time.strftime("%F %T"), "refused (%s); pausing %d seconds" % (why, pause), flush=True)


def first(pattern, text):
    found = re.search(pattern, text, re.S | re.I)
    return " ".join(html.unescape(found.group(1)).split()) if found else ""


def media(text, ext):
    """The first audio or video file the page's player offers, preferring the normal-size one."""
    urls = [u for u in re.findall(MEDIA + ext, text) if "%" not in u]
    plain = [u for u in urls if not re.search(r"_(hq|hi|mobile)\." + ext + "$", u)]
    return (plain or urls or [""])[0]


def parse(body):
    cls = first(r'<body[^>]+class="([^"]*)"', body)
    if '"NewsArticle"' in body or re.search(r"\b(pg|page)-article\b", cls):
        kind = "news"
    elif re.search(r"\b(pg|page)-video\b", cls):
        kind = "video"
    elif re.search(r"\b(pg|page)-(prog|program|audio)\b", cls):
        kind = "program"
    else:
        kind = "other"
    return (first(r"<title>(.*?)</title>", body), first(r'<time[^>]+datetime="(\d{4}-\d\d-\d\d)', body), kind,
            first(r'<meta name="description" content="([^"]*)"', body)[:1000], media(body, "mp3"), media(body, "mp4"))


def get(ts, url):
    request = urllib.request.Request("https://web.archive.org/web/%sid_/%s" % (ts, url),
                                     headers={"User-Agent": "wayback-labs-explorer", "Accept-Encoding": "gzip"})
    with urllib.request.urlopen(request, timeout=90) as response:
        raw = response.read(1500000)
        encoding = response.headers.get("Content-Encoding", "")
    if raw[:2] == b"\x1f\x8b":
        raw = zlib.decompressobj(31).decompress(raw)
    elif encoding == "deflate":
        raw = zlib.decompressobj().decompress(raw)
    text = raw.decode("utf-8", "replace")
    if "<title>Internet Archive: Temporarily Offline</title>" in text:
        raise OSError("temporarily offline")
    return text


def fetch(job):
    """One story -> the row to save, or None to try again in a later run."""
    global refusals
    num, ts, url = job
    for attempt in range(4):
        wait_turn()
        try:
            row = parse(get(ts, url))
            with lock:
                refusals = 0
            return (num, url, ts, 200) + row
        except urllib.error.HTTPError as error:
            if error.code == 429 or error.code >= 500:
                refused("HTTP %d for %s" % (error.code, url))
                continue
            return (num, url, ts, error.code, "", "", "", "", "", "")
        except urllib.error.URLError as error:
            if isinstance(error.reason, ConnectionRefusedError):
                refused("connection refused")
            else:
                time.sleep(20 * (attempt + 1))
        except (OSError, zlib.error, ValueError) as error:
            print("retry %d: %s %s" % (attempt + 1, num, error), flush=True)
            time.sleep(20 * (attempt + 1))
    return None


def jobs(cdxdir, done):
    """(number, save time, address) for every story not read yet."""
    best = read(cdxdir)
    todo = [n for n in best if n not in done]
    todo.sort(key=lambda n: (best[n][1] is not None, hashlib.sha1(str(n).encode()).digest()))
    return [(n, best[n][2], best[n][3]) for n in todo]


def main(cdxdir, out):
    db = sqlite3.connect(out, timeout=120)
    db.execute("PRAGMA journal_mode=WAL")
    db.execute("""CREATE TABLE IF NOT EXISTS pages(id INTEGER PRIMARY KEY, url TEXT NOT NULL, ts TEXT NOT NULL,
                  status INTEGER NOT NULL, title TEXT, day TEXT, kind TEXT, summary TEXT, audio TEXT, video TEXT)""")
    db.commit()
    done = {r[0] for r in db.execute("SELECT id FROM pages")}
    todo = jobs(cdxdir, done)
    print("%d read already, %d to go" % (len(done), len(todo)), flush=True)
    count = 0
    with ThreadPoolExecutor(WORKERS) as pool:
        # In batches, so that stopping the program does not wait for the whole list.
        for start in range(0, len(todo), 60):
            for row in pool.map(fetch, todo[start:start + 60]):
                if row:
                    db.execute("INSERT OR REPLACE INTO pages VALUES (?,?,?,?,?,?,?,?,?,?)", row)
                    count += 1
                    db.commit()
            if start % 600 == 0:
                print(time.strftime("%F %T"), "%d read in this run" % count, flush=True)
    print("done: %d read, %d left for a later run" % (count, len(todo) - count), flush=True)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
