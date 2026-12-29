#!/usr/bin/env python3
"""Martí Noticias Explorer: martinoticias.com articles the Wayback Machine saved.

Every view has its own address (GET parameters) and real links, so it can be archived.
The pages use no JavaScript.
"""
import calendar
import datetime
import itertools
import os
import re
import secrets
import sqlite3
import unicodedata
from urllib.parse import urlencode
from zoneinfo import ZoneInfo

from flask import Flask, Response, jsonify, redirect, render_template, request
from markupsafe import Markup, escape

from homepages import HOME, home_url

app = Flask(__name__)
HERE = os.path.dirname(os.path.abspath(__file__))
DB = os.environ.get("MARTI_DB") or os.path.join(HERE, "..", "data", "articles.sqlite")
BASE = "https://wayback-labs.sf.archive.org/martinoticias/"
# The studio serves the app under this path; set to "/" to run it on your own machine.
ROOT = os.environ.get("BASE_PATH", "/martinoticias/")
PACIFIC = ZoneInfo("America/Los_Angeles")
PER_PAGE = 50
# Kinds of story a visitor can narrow to, and the condition each adds.
KINDS = {"news": ("News articles", "kind = 'news'"), "program": ("Programs", "kind = 'program'"),
         "video": ("Video", "kind = 'video'"), "listen": ("Can be played", "media != ''")}
# Pictures of those home pages, made by tools/home_shots.py.
SHOTS = {name[:4] for name in os.listdir(os.path.join(HERE, "static", "home"))} \
    if os.path.isdir(os.path.join(HERE, "static", "home")) else set()
# The topic strip: a label in Spanish and the search it runs.
TOPICS = [("Cuba", "cuba"), ("Derechos humanos", '"derechos humanos"'), ("Presos políticos", '"presos políticos"'),
          ("Damas de Blanco", '"damas de blanco"'), ("Apagones", "apag*"), ("Migración", "migra*"),
          ("Economía", "econom*"), ("Estados Unidos", "eeuu"), ("Venezuela", "venezuela"), ("Béisbol", "beisbol")]
_cache = {}


def query(sql, args=()):
    db = sqlite3.connect("file:%s?mode=ro" % DB, uri=True)
    db.row_factory = sqlite3.Row
    try:
        return db.execute(sql, args).fetchall()
    finally:
        db.close()


def meta():
    return dict(tuple(r) for r in query("SELECT k, v FROM meta"))


def cached(key, make):
    """Keep a value until the index is rebuilt or the day changes."""
    stamp = (meta()["built"], datetime.datetime.now(PACIFIC).date())
    hit = _cache.get(key)
    if not hit or hit[0] != stamp:
        hit = _cache[key] = (stamp, make())
    return hit[1]


def human_date(ts):
    d = datetime.datetime.strptime(ts[:8], "%Y%m%d")
    return "%s %d, %d" % (calendar.month_name[d.month], d.day, d.year)


def month_name(m):
    return "%s %d" % (calendar.month_name[m % 100], m // 100)


def years():
    return query("SELECT month/100, sum(n) FROM months GROUP BY 1 ORDER BY 1")


def fold(text):
    """Lower case, without accents: how the search index compares words."""
    return "".join(c for c in unicodedata.normalize("NFD", text.lower()) if unicodedata.category(c) != "Mn")


def parse(q):
    """Search text -> (full-text query, words to mark, word beginnings to mark).

    Plain words must all appear. "Quoted words" must appear together. A word ending in *
    matches any ending. Only letters, digits and _ from the visitor reach the query, each
    inside double quotes, so nothing typed can be read as a search operator.
    """
    parts, words, starts = [], set(), set()
    for phrase, word, star in re.findall(r'"([^"]*)"|(\w+)(\*?)', q)[:20]:
        inner = re.findall(r"\w+", phrase)[:10]
        if inner:
            parts.append('"%s"' % " ".join(inner))
            words.update(fold(w) for w in inner)
        elif word and star and len(word) > 1:
            parts.append('"%s"*' % word)
            starts.add(fold(word))
        elif word:
            parts.append('"%s"' % word)
            words.add(fold(word))
    return " ".join(parts), words, starts


def marked(title, words, starts):
    """The headline with the words that matched the search inside <mark>."""
    if not words and not starts:
        return title
    out = []
    for piece in re.split(r"(\w+)", title):
        folded = fold(piece)
        hit = piece and (folded in words or any(folded.startswith(s) for s in starts))
        out.append(Markup("<mark>%s</mark>") % piece if hit else escape(piece))
    return Markup("").join(out)


def snippet(text, words, starts, length=220):
    """About `length` characters of the summary, around the first word that matched."""
    if len(text) <= length:
        return marked(text, words, starts)
    start = 0
    for found in re.finditer(r"\w+", text):
        folded = fold(found.group())
        if folded in words or any(folded.startswith(s) for s in starts):
            if found.end() > length:
                start = text.rfind(" ", 0, max(0, found.start() - 60)) + 1
            break
    piece = text[start:start + length]
    if start + length < len(text):
        piece = piece.rsplit(" ", 1)[0] + " …"
    return marked(("… " if start else "") + piece, words, starts)


def where(q, year=None, month=None, kind="", show=""):
    """The WHERE clause, built from fixed text only, and its bound values."""
    clauses, args = [], []
    fts = parse(q)[0]
    if fts:
        clauses.append("id IN (SELECT rowid FROM search WHERE search MATCH ?)")
        args.append(fts)
    if year:
        clauses.append("month BETWEEN ? AND ?")
        args += [year * 100 + (month or 1), year * 100 + (month or 12)]
    if kind in KINDS:
        clauses.append(KINDS[kind][1])
    if show:
        clauses.append("show = ?")
        args.append(show)
    return (" WHERE " + " AND ".join(clauses) if clauses else ""), args


def counts(q, year=None, kind="", show=""):
    """Stories per year, or per month of one year, that match the search."""
    clause, args = where(q, year, None, kind, show)
    unit = "month % 100" if year else "month / 100"
    return dict(tuple(r) for r in query("SELECT " + unit + ", count(*) FROM articles" + clause + " GROUP BY 1", args))


def bars(items, link, current):
    """Rows for a bar chart: label, count, bar length 0-100, link, whether it is the current one."""
    top = max([n for _, _, n in items] + [1])
    return [{"label": label, "n": n, "p": max(1, round(100 * n / top)) if n else 0,
             "href": link(key) if n else None, "on": key == current} for key, label, n in items]


def search(q, year, month, order, page, kind="", show=""):
    clause, args = where(q, year, month, kind, show)
    total = query("SELECT count(*) FROM articles" + clause, args)[0][0]
    direction = "ASC" if order == "oldest" else "DESC"
    rows = query("SELECT * FROM articles" + clause +
                 " ORDER BY month %s, day %s, id %s LIMIT ? OFFSET ?" % (direction, direction, direction),
                 args + [PER_PAGE, (page - 1) * PER_PAGE])
    return total, rows


def story(row, words=(), starts=()):
    title, ts, url, day = row["title"], row["ts"], row["url"], row["day"]
    return {"title": marked(title, words, starts), "plain": title, "month": row["month"],
            "saved": human_date(ts), "published": human_date(day.replace("-", "")) if day else "",
            "kind": {"news": "News article", "program": "Program", "video": "Video"}.get(row["kind"], ""),
            "summary": snippet(row["summary"], words, starts) if row["summary"] else "",
            "media": row["media"], "medium": row["medium"],
            "latest": "https://web.archive.org/web/2/" + url, "copies": "https://web.archive.org/web/*/" + url}


def topics():
    def make():
        return [(label, q, query("SELECT count(*) FROM search WHERE search MATCH ?", (parse(q)[0],))[0][0])
                for label, q in TOPICS]
    return cached("topics", make)


def this_month():
    """One story from this calendar month in each earlier year; the pick changes daily."""
    def make():
        today = datetime.datetime.now(PACIFIC).date()
        picks = []
        for year, _ in reversed(years()):
            if year >= today.year:
                continue
            rows = query("SELECT * FROM articles WHERE month = ? AND length(title) BETWEEN 40 AND 110 "
                         "ORDER BY ((id + ?) * 2654435761) % 1000003 LIMIT 1", (year * 100 + today.month, today.toordinal()))
            picks += [story(r) for r in rows]
        return today.month, picks[:8]
    return cached("this_month", make)


def shots(stamps):
    return [{"ts": ts, "year": ts[:4], "date": human_date(ts), "href": home_url(ts),
             "img": "static/home/%s.jpg" % ts[:4] if ts[:4] in SHOTS else None} for ts in stamps]


app.jinja_env.filters["n"] = lambda n: "{:,}".format(n or 0)
app.jinja_env.globals.update(month_name=month_name, calendar=calendar)


@app.context_processor
def inject():
    built = datetime.datetime.fromisoformat(meta()["built"]).astimezone(PACIFIC)
    text = "%s %d, %d, %s %s" % (calendar.month_name[built.month], built.day, built.year,
                                built.strftime("%-I:%M %p"), built.tzname())
    return {"root": ROOT, "updated_iso": built.isoformat(timespec="minutes"), "updated_txt": text,
            "topics": topics(), "a": {"q": ""}}


def number(name, low, high):
    value = request.args.get(name, "")
    if re.fullmatch(r"[0-9]{1,6}", value) and low <= int(value) <= high:
        return int(value)
    return None


def page_numbers(page, pages):
    """Page numbers to offer, with None where some are left out."""
    keep = sorted({1, pages} | {p for p in range(page - 2, page + 3) if 1 <= p <= pages})
    out = []
    for p in keep:
        if out and p - out[-1] > 1:
            out.append(None)
        out.append(p)
    return out


@app.route("/")
def index():
    a = {"q": request.args.get("q", "").strip()[:200], "year": number("year", 2000, 2100),
         "month": number("month", 1, 12), "order": "oldest" if request.args.get("order") == "oldest" else "",
         "page": number("page", 1, 999999) or 1,
         "type": request.args.get("type", "") if request.args.get("type", "") in KINDS else "",
         "show": fold(request.args.get("show", ""))[:200]}
    if not a["year"]:
        a["month"] = None

    def link(**over):
        d = {k: v for k, v in {**a, "page": None, **over}.items() if v}
        return "./" + ("?" + urlencode(d) if d else "")

    per_year = counts(a["q"], kind=a["type"], show=a["show"])
    year_bars = bars([(y, str(y), per_year.get(y, 0)) for y, _ in years()],
                     lambda y: link(year=y, month=None), a["year"])
    if not (a["q"] or a["year"] or a["type"] or a["show"]):
        latest = [story(r) for r in query("SELECT * FROM articles ORDER BY month DESC, day DESC, id DESC LIMIT 8")]
        month, picks = this_month()
        every = shots(HOME)
        return render_template("index.html", a=a, meta=meta(), year_bars=year_bars, latest=latest,
                               month=calendar.month_name[month], picks=picks, span=years(),
                               shots=[every[2], every[8], every[13], every[22]], shot_count=len(HOME))

    total, rows = search(a["q"], a["year"], a["month"], a["order"], a["page"], a["type"], a["show"])
    show_name = ""
    if a["show"]:
        found = query("SELECT name FROM shows WHERE show = ?", (a["show"],))
        show_name = found[0][0] if found else a["show"]
    pages = max(1, -(-total // PER_PAGE))
    _, words, starts = parse(a["q"])
    groups = [(month_name(m), [story(r, words, starts) for r in rs])
              for m, rs in itertools.groupby(rows, key=lambda r: r["month"])]
    month_bars = []
    if a["year"]:
        per_month = counts(a["q"], a["year"], a["type"], a["show"])
        month_bars = bars([(m, calendar.month_abbr[m], per_month.get(m, 0)) for m in range(1, 13)],
                          lambda m: link(month=m), a["month"])
    period = ("%s %d" % (calendar.month_name[a["month"]], a["year"]) if a["month"] else str(a["year"])) if a["year"] else ""
    # The search as typed; quote marks are added only when the visitor used none.
    shown = a["q"] if '"' in a["q"] else "\u201c%s\u201d" % a["q"]
    return render_template("results.html", a=a, period=period, shown=shown, total=total, groups=groups, pages=pages, link=link,
                           numbers=page_numbers(a["page"], pages), year_bars=year_bars, month_bars=month_bars,
                           kinds=[(k, label) for k, (label, _) in KINDS.items()], show_name=show_name,
                           meta=meta())


@app.route("/programs")
def programs():
    shows = query("SELECT show, name, n FROM shows ORDER BY n DESC, name LIMIT 500")
    return render_template("programs.html", shows=shows, meta=meta())


@app.route("/front-pages")
def front_pages():
    return render_template("front.html", shots=shots(HOME))


@app.route("/about")
def about():
    return render_template("about.html", meta=meta(), years=years())


@app.route("/random")
def random_story():
    """Send the visitor to the newest saved copy of a story picked at random."""
    pick = secrets.randbelow(query("SELECT max(id) FROM articles")[0][0]) + 1
    url = query("SELECT url FROM articles WHERE id >= ? ORDER BY id LIMIT 1", (pick,))[0][0]
    response = redirect("https://web.archive.org/web/2/" + url, 302)
    response.headers["Cache-Control"] = "no-store"
    return response


@app.route("/healthz")
def healthz():
    try:
        return jsonify(status="ok", articles=int(meta()["total"]))
    except sqlite3.Error:
        app.logger.exception("health check failed")
        return jsonify(status="error"), 500


@app.route("/sitemap.xml")
def sitemap():
    urls = [BASE, BASE + "programs", BASE + "front-pages", BASE + "about"]
    urls += [BASE + "?" + urlencode({"q": q}).replace("&", "&amp;") for _, q in TOPICS]
    for (m,) in query("SELECT month FROM months ORDER BY 1"):
        if m % 100 and (BASE + "?year=%d" % (m // 100)) not in urls:
            urls.append(BASE + "?year=%d" % (m // 100))
        urls.append(BASE + "?year=%d&amp;month=%d" % (m // 100, m % 100))
    body = ('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
            "".join("<url><loc>%s</loc></url>\n" % u for u in urls) + "</urlset>\n")
    return Response(body, mimetype="application/xml")


@app.after_request
def headers(response):
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    # The script hash and apollo.archive.org are the studio's analytics tag, added by its web server.
    response.headers["Content-Security-Policy"] = (
        "default-src 'self'; style-src 'self'; "
        "script-src 'self' 'sha256-oUkQpwr/1oQ3HOVfTwJZKFLjHZ6JN9btp5Uy2f2K7Cg=' https://apollo.archive.org; "
        "connect-src 'self' https://apollo.archive.org; img-src 'self' https://apollo.archive.org; "
        "media-src https://web.archive.org; "
        "frame-ancestors 'self'; base-uri 'self'; form-action 'self'")
    return response


@app.errorhandler(404)
def not_found(_error):
    if request.path.startswith("/static/"):
        return Response("", 404)
    return redirect(BASE, 302)


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=int(os.environ.get("PORT", "8000")), threaded=True)
