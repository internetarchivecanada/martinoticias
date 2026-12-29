#!/usr/bin/env python3
"""Turn the Wayback index files (tools/cdx_pull.py) into data/articles.sqlite.

One row per article number. The headline is read from the words in the article's
address. Article numbers rise over time, so an article was published no later than
the first save of any higher-numbered one: that gives the estimated month.
Standard library only.  Usage: load.py CDXDIR OUT.sqlite
"""
import datetime
import glob
import gzip
import os
import re
import sqlite3
import sys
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


def main(cdxdir, out):
    best = read(cdxdir)
    if not best:
        raise SystemExit("no articles found in " + cdxdir)
    month, rows = "999999", []
    for num in sorted(best, reverse=True):
        first, title, ts, url = best[num]
        month = min(month, first[:6])
        if title:
            rows.append((num, title, int(month), ts, url))
    tmp = out + ".tmp"
    if os.path.exists(tmp):
        os.remove(tmp)
    db = sqlite3.connect(tmp)
    db.executescript("""
        CREATE TABLE articles(id INTEGER PRIMARY KEY, title TEXT NOT NULL, month INTEGER NOT NULL,
                              ts TEXT NOT NULL, url TEXT NOT NULL);
        CREATE VIRTUAL TABLE search USING fts5(title, content='articles', content_rowid='id',
                                               tokenize="unicode61 remove_diacritics 2");
        CREATE TABLE months(month INTEGER PRIMARY KEY, n INTEGER NOT NULL);
        CREATE TABLE meta(k TEXT PRIMARY KEY, v TEXT NOT NULL);
    """)
    db.executemany("INSERT INTO articles VALUES (?,?,?,?,?)", rows)
    db.execute("INSERT INTO search(search) VALUES ('rebuild')")
    db.execute("CREATE INDEX by_month ON articles(month, id)")
    db.execute("INSERT INTO months SELECT month, count(*) FROM articles GROUP BY month")
    now = datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="minutes")
    db.executemany("INSERT INTO meta VALUES (?,?)",
                   [("built", now), ("total", str(len(rows))), ("untitled", str(len(best) - len(rows)))])
    db.commit()
    db.close()
    os.replace(tmp, out)
    print(f"{len(rows):,} articles with headlines, {len(best) - len(rows):,} without")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
