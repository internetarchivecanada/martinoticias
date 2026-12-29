#!/usr/bin/env python3
"""Turn the Wayback index files (tools/cdx_pull.py) into data/articles.sqlite.

One row per article number. Where tools/fetch_stories.py has read the saved page, the
headline, date, summary and kind of story come from the page. Otherwise the headline is
read from the words in the article's address, and the month is an estimate: article
numbers rise over time, so an article was published no later than the first save of any
higher-numbered one. Audio and video are offered only when the media index shows the
Wayback Machine saved the file.
Standard library only.  Usage: load.py CDXDIR OUT.sqlite [STORIES.sqlite]
"""
import datetime
import glob
import gzip
import os
import re
import sqlite3
import sys
import unicodedata
from urllib.parse import unquote, urlsplit

# Addresses are lower case. These words are always written with capitals: acronyms, countries,
# cities and well-known surnames. Words that are also ordinary Spanish words are left out.
CAPITALS = {
    "alemania": "Alemania", "bayamo": "Bayamo", "biden": "Biden", "bogotá": "Bogotá",
    "bolivia": "Bolivia", "brasil": "Brasil", "bush": "Bush", "camaguey": "Camaguey", "camagüey": "Camagüey",
    "canadá": "Canadá", "caracas": "Caracas", "caribe": "Caribe", "castro": "Castro", "centroamérica": "Centroamérica",
    "chavez": "Chavez", "chile": "Chile", "china": "China", "chávez": "Chávez", "cia": "CIA",
    "cidh": "CIDH", "cienfuegos": "Cienfuegos", "clinton": "Clinton", "colombia": "Colombia", "covid": "COVID",
    "cuba": "Cuba", "díaz-canel": "Díaz-Canel", "ecuador": "Ecuador", "ee": "EE", "eeuu": "EEUU",
    "españa": "España", "etecsa": "ETECSA", "europa": "Europa", "fariñas": "Fariñas", "fbi": "FBI",
    "fidel": "Fidel", "florida": "Florida", "francia": "Francia", "guaidó": "Guaidó", "guantanamo": "Guantanamo",
    "guantánamo": "Guantánamo", "guatemala": "Guatemala", "habana": "Habana", "haiti": "Haiti", "haití": "Haití",
    "hialeah": "Hialeah", "holguin": "Holguin", "holguín": "Holguín", "honduras": "Honduras", 
    "israel": "Israel", "italia": "Italia", "japón": "Japón", "kremlin": "Kremlin",
    "latinoamérica": "Latinoamérica", "madrid": "Madrid", "maduro": "Maduro", "managua": "Managua", "mariel": "Mariel",
    "marti": "Marti", "martí": "Martí", "menéndez": "Menéndez", "mexico": "Mexico",
    "miami": "Miami", "moscú": "Moscú", "méxico": "México", "nicaragua": "Nicaragua", "obama": "Obama",
    "oea": "OEA", "onu": "ONU", "ortega": "Ortega", "otan": "OTAN", "panama": "Panama",
    "panamá": "Panamá", "paraguay": "Paraguay", "payá": "Payá", "pentágono": "Pentágono", "putin": "Putin",
    "raúl": "Raúl", "rusia": "Rusia", "siria": "Siria", "sudamérica": "Sudamérica", "texas": "Texas",
    "trump": "Trump", "ucrania": "Ucrania", "ue": "UE", "unpacu": "UNPACU", "uruguay": "Uruguay",
    "uu": "UU", "varadero": "Varadero", "vaticano": "Vaticano", "venezuela": "Venezuela", "washington": "Washington",
    "york": "York",
}
PATH = re.compile(r"^/(?:a|content)/(?:([^/]+)/)?(\d{1,8})\.html$")


def headline(slug):
    split = unquote(slug, errors="replace").replace("-", " ").replace("_", " ").split()
    words = " ".join(CAPITALS.get(w.lower(), w) for w in split)
    if not words or words.lower() == "article" or "\ufffd" in words or not any(ch.isalpha() for ch in words):
        return None
    for i, ch in enumerate(words):
        if ch.isalpha():
            return words[:i] + ch.upper() + words[i + 1:]


def same_page(url):
    """What the Wayback Machine treats as one address: host without www or port, and path, in any case."""
    parts = urlsplit(url)
    return (parts.hostname or "").removeprefix("www.") + unquote(parts.path).lower()


def read(cdxdir):
    best = {}  # id -> [first_ts, headline, ts_of_link, url_of_link]
    plain = set()  # addresses saved with nothing after the path
    for path in sorted(glob.glob(os.path.join(cdxdir, "*.gz"))):
        with gzip.open(path, "rt", encoding="utf-8", errors="replace") as fh:
            for line in fh:
                parts = line.split()
                if len(parts) != 2 or not re.fullmatch(r"\d{14}", parts[0]):
                    continue
                ts, url = parts
                m = PATH.match(urlsplit(url).path)
                if not m:
                    continue
                if not re.search(r"[?#]", url.rstrip("?")):
                    plain.add(same_page(url))
                num = int(m.group(2))
                title = headline(m.group(1)) if m.group(1) else None
                cur = best.get(num)
                if cur is None:
                    best[num] = [ts, title, ts, url]
                    continue
                cur[0] = min(cur[0], ts)
                # Prefer an address that carries the headline, then the earliest save.
                if title and (cur[1] is None or ts < cur[2]):
                    cur[1:] = [title, ts, url]
    # Tracking suffixes (?utm_source=, ?nocache=) are filed as separate addresses, each with few
    # copies. Drop the suffix when the plain address was saved too; otherwise keep it.
    for cur in best.values():
        url = cur[3].rstrip("?")
        if same_page(url) in plain:
            url = re.split(r"[?#]", url, maxsplit=1)[0]
        cur[3] = url
    return best


# Titles that say nothing: file codes such as V-012_050722, the live stream, the site's own name.
NO_TITLE = re.compile(r"^[a-z]{1,3}[-_ ]?\d{2,3}[-_ ]\d{4,}|^audio en vivo|^(radio |tv )?mart[ií]( noticias)?$", re.I)


def fold(text):
    """Lower case, without accents, single spaces: one name for one program."""
    plain = "".join(c for c in unicodedata.normalize("NFD", text.lower()) if unicodedata.category(c) != "Mn")
    return " ".join(plain.split())


def page_title(title):
    title = re.sub(r"\s*\|\s*(Mart[ií] Noticias|Martinoticias\.com/?|Radio y Televisi[oó]n Mart[ií])\s*$", "",
                   " ".join((title or "").split()), flags=re.I)
    return None if not title or NO_TITLE.search(title) else title


def page_day(day, first_save):
    """The date printed on the page, unless it cannot be right: after the page was first saved."""
    if not day or day < "2000-01-01":
        return ""
    try:
        d = datetime.date.fromisoformat(day)
    except ValueError:
        return ""
    saved = datetime.datetime.strptime(first_save[:8], "%Y%m%d").date()
    return day if d <= saved + datetime.timedelta(days=2) else ""


def same_broadcast(address, day):
    """A file filed under a date far from the story's own date belongs to something else."""
    found = re.search(r"/(20\d\d)/(\d\d)/(\d\d)/", address)
    if not found or not day:
        return True
    try:
        filed = datetime.date(*map(int, found.groups()))
    except ValueError:
        return True
    return abs((filed - datetime.date.fromisoformat(day)).days) <= 31


def read_pages(path):
    """Number -> what tools/fetch_stories.py read on that story's page."""
    if not path or not os.path.exists(path):
        return {}
    db = sqlite3.connect(path, timeout=120)
    try:
        return {r[0]: r[1:] for r in db.execute(
            "SELECT id, title, day, kind, summary, audio, video FROM pages WHERE status = 200")}
    finally:
        db.close()


def saved_media(cdxdir):
    """Audio and video address -> (time of a saved copy, the address as saved)."""
    saved = {}
    for path in glob.glob(os.path.join(cdxdir, "media", "*.gz")):
        with gzip.open(path, "rt", encoding="utf-8", errors="replace") as fh:
            for line in fh:
                parts = line.split()
                if len(parts) == 2 and re.fullmatch(r"\d{14}", parts[0]) and re.search(r"\.(mp3|mp4)$", parts[1], re.I):
                    saved.setdefault(same_page(parts[1]), (parts[0], parts[1]))
    return saved


def main(cdxdir, out, stories=None):
    best = read(cdxdir)
    pages = read_pages(stories)
    saved = saved_media(cdxdir)
    if not best:
        raise SystemExit("no articles found in " + cdxdir)
    month, rows = "999999", []
    count = {"news": 0, "program": 0, "video": 0, "media": 0}
    for num in sorted(best, reverse=True):
        first, slug_title, ts, url = best[num]
        month = min(month, first[:6])
        title, day, kind, summary, audio, video = pages.get(num, ("", "", "", "", "", ""))
        clip = bool(title) and NO_TITLE.search(title)
        title = page_title(title) or slug_title
        if not title:
            continue
        day = "" if clip else page_day(day, first)
        kind = kind if kind in ("news", "program", "video") else ""
        summary = "" if not summary or fold(summary) == fold(title) else summary
        media, medium = "", ""
        # Only broadcast pages: a news article's player is often an unrelated clip from years later.
        players = {"program": ((audio, "audio"), (video, "video")), "video": ((video, "video"), (audio, "audio"))}
        for address, what in players.get(kind, ()):
            copy = saved.get(same_page(address)) if address and same_broadcast(address, day) else None
            if copy:
                media, medium = "https://web.archive.org/web/%sid_/%s" % copy, what
                break
        if kind:
            count[kind] += 1
        count["media"] += bool(media)
        rows.append((num, title, int(day[:4] + day[5:7] if day else month), ts, url, day, kind, summary, media, medium,
                     fold(title) if kind == "program" else ""))
    tmp = out + ".tmp"
    if os.path.exists(tmp):
        os.remove(tmp)
    db = sqlite3.connect(tmp)
    db.executescript("""
        CREATE TABLE articles(id INTEGER PRIMARY KEY, title TEXT NOT NULL, month INTEGER NOT NULL,
                              ts TEXT NOT NULL, url TEXT NOT NULL, day TEXT NOT NULL, kind TEXT NOT NULL,
                              summary TEXT NOT NULL, media TEXT NOT NULL, medium TEXT NOT NULL,
                              show TEXT NOT NULL);
        CREATE VIRTUAL TABLE search USING fts5(title, summary, content='articles', content_rowid='id',
                                               tokenize="unicode61 remove_diacritics 2");
        CREATE TABLE months(month INTEGER PRIMARY KEY, n INTEGER NOT NULL);
        CREATE TABLE shows(show TEXT PRIMARY KEY, name TEXT NOT NULL, n INTEGER NOT NULL);
        CREATE TABLE meta(k TEXT PRIMARY KEY, v TEXT NOT NULL);
    """)
    db.executemany("INSERT INTO articles VALUES (?,?,?,?,?,?,?,?,?,?,?)", rows)
    db.execute("INSERT INTO search(search) VALUES ('rebuild')")
    db.execute("CREATE INDEX by_month ON articles(month, day, id)")
    db.execute("CREATE INDEX by_kind ON articles(kind, month, day, id)")
    db.execute("CREATE INDEX by_show ON articles(show, month, day, id)")
    db.execute("INSERT INTO months SELECT month, count(*) FROM articles GROUP BY month")
    # A program is a title used at least three times. Its name is shown as most often written.
    names = {}
    for row in rows:
        if row[10]:
            spellings = names.setdefault(row[10], {})
            spellings[row[1]] = spellings.get(row[1], 0) + 1
    db.executemany("INSERT INTO shows VALUES (?,?,?)",
                   [(k, max(v, key=v.get), sum(v.values())) for k, v in names.items() if sum(v.values()) >= 3])
    now = datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="minutes")
    db.executemany("INSERT INTO meta VALUES (?,?)",
                   [("built", now), ("total", str(len(rows))), ("untitled", str(len(best) - len(rows))),
                    ("read", str(len(pages)))] + [(k, str(v)) for k, v in count.items()])
    db.commit()
    db.close()
    os.replace(tmp, out)
    print(f"{len(rows):,} stories with headlines, {len(best) - len(rows):,} without; {len(pages):,} pages read,"
          f" {count['news']:,} news, {count['program']:,} programs, {count['video']:,} videos,"
          f" {count['media']:,} with saved audio or video")


if __name__ == "__main__":
    main(*sys.argv[1:4])
