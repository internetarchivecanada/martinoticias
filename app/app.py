#!/usr/bin/env python3
"""Martí Noticias Explorer: martinoticias.com articles the Wayback Machine saved.

Every view has its own address (GET parameters) and real links, so it can be archived.
"""
import calendar
import datetime
import os
import re
import sqlite3
from urllib.parse import urlencode
from zoneinfo import ZoneInfo

from flask import Flask, Response, jsonify, redirect, render_template, request

app = Flask(__name__)
DB = os.environ.get("MARTI_DB") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "articles.sqlite")
BASE = "https://wayback-labs.sf.archive.org/martinoticias/"
# The studio serves the app under this path; set to "/" to run it on your own machine.
ROOT = os.environ.get("BASE_PATH", "/martinoticias/")
PER_PAGE = 50
# One saved copy of the home page from each year, from the Wayback Machine's index.
HOME = ["20020526173627", "20030607194128", "20040707084411", "20050701080520", "20060702181103",
        "20070710193948", "20080701041948", "20090701175545", "20100701115048", "20110105031635",
        "20120605000836", "20130707101401", "20140611192335", "20150707072840", "20160702100008",
        "20170701213839", "20180701033134", "20190602033503", "20200601003020", "20210601142746",
        "20220601002506", "20230701073930", "20240701020951", "20250701004135", "20260707165844"]


def home_url(ts):
    # From late 2018 to 2023 the home page was at the Radio Televisión Martí address.
    host = "https://www.radiotelevisionmarti.com/" if "2019" <= ts[:4] <= "2022" else "http://www.martinoticias.com/"
    return "https://web.archive.org/web/%s/%s" % (ts, host)


def query(sql, args=()):
    db = sqlite3.connect("file:%s?mode=ro" % DB, uri=True)
    try:
        return db.execute(sql, args).fetchall()
    finally:
        db.close()


def meta():
    return dict(query("SELECT k, v FROM meta"))


def human_date(ts):
    d = datetime.datetime.strptime(ts[:8], "%Y%m%d")
    return "%s %d, %d" % (calendar.month_name[d.month], d.day, d.year)


def month_name(m):
    return "%s %d" % (calendar.month_name[m % 100], m // 100)


def years():
    return query("SELECT month/100, sum(n) FROM months GROUP BY 1 ORDER BY 1")


app.jinja_env.filters["n"] = lambda n: "{:,}".format(n or 0)
app.jinja_env.globals.update(human_date=human_date, home_url=home_url, month_name=month_name, calendar=calendar)


@app.context_processor
def inject():
    built = datetime.datetime.fromisoformat(meta()["built"]).astimezone(ZoneInfo("America/Los_Angeles"))
    text = "%s %d, %d, %s %s" % (calendar.month_name[built.month], built.day, built.year,
                                built.strftime("%-I:%M %p"), built.tzname())
    return {"root": ROOT, "updated_iso": built.isoformat(timespec="minutes"), "updated_txt": text}


def number(name, low, high):
    value = request.args.get(name, "")
    if re.fullmatch(r"[0-9]{1,6}", value) and low <= int(value) <= high:
        return int(value)
    return None


def match(q):
    """The WHERE condition and value for the search words, or None when there are none."""
    words = re.findall(r"\w+", q)[:20]
    if not words:
        return None
    return "id IN (SELECT rowid FROM search WHERE search MATCH ?)", " ".join('"%s"' % w for w in words)


def counts(q, year=None):
    """Stories per year, or per month of one year, that match the search words."""
    found = match(q)
    unit = "month % 100" if year else "month / 100"
    where = [found[0]] if found else []
    args = [found[1]] if found else []
    if year:
        where.append("month BETWEEN ? AND ?")
        args += [year * 100 + 1, year * 100 + 12]
    clause = " WHERE " + " AND ".join(where) if where else ""
    return dict(query("SELECT " + unit + ", count(*) FROM articles" + clause + " GROUP BY 1", args))


def search(q, year, month, order, page):
    where, args = [], []
    found = match(q)
    if found:
        where.append(found[0])
        args.append(found[1])
    if year:
        low, high = (year * 100 + month,) * 2 if month else (year * 100 + 1, year * 100 + 12)
        where.append("month BETWEEN ? AND ?")
        args += [low, high]
    clause = " WHERE " + " AND ".join(where) if where else ""
    total = query("SELECT count(*) FROM articles" + clause, args)[0][0]
    direction = "ASC" if order == "oldest" else "DESC"
    rows = query("SELECT title, month, ts, url FROM articles" + clause +
                 " ORDER BY month %s, id %s LIMIT ? OFFSET ?" % (direction, direction),
                 args + [PER_PAGE, (page - 1) * PER_PAGE])
    return total, rows


@app.route("/")
def index():
    a = {"q": request.args.get("q", "").strip()[:200], "year": number("year", 2000, 2100),
         "month": number("month", 1, 12), "order": "oldest" if request.args.get("order") == "oldest" else "",
         "page": number("page", 1, 999999) or 1}
    if not a["year"]:
        a["month"] = None
    total, rows = search(a["q"], a["year"], a["month"], a["order"], a["page"])
    pages = max(1, -(-total // PER_PAGE))

    def link(**over):
        d = {k: v for k, v in {**a, "page": None, **over}.items() if v}
        return "./" + ("?" + urlencode(d) if d else "")

    per_year = counts(a["q"])
    months = sorted(counts(a["q"], a["year"]).items()) if a["year"] else []
    return render_template("index.html", a=a, total=total, rows=rows, pages=pages, link=link,
                           years=[(y, per_year.get(y, 0)) for y, _ in years()], months=months, meta=meta())


@app.route("/front-pages")
def front_pages():
    return render_template("front.html", home=HOME)


@app.route("/about")
def about():
    return render_template("about.html", meta=meta(), years=years())


@app.route("/healthz")
def healthz():
    try:
        return jsonify(status="ok", articles=int(meta()["total"]))
    except sqlite3.Error:
        app.logger.exception("health check failed")
        return jsonify(status="error"), 500


@app.route("/sitemap.xml")
def sitemap():
    urls = [BASE, BASE + "front-pages", BASE + "about"]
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
        "frame-ancestors 'self'; base-uri 'self'; form-action 'self'")
    return response


@app.errorhandler(404)
def not_found(_error):
    if request.path.startswith("/static/"):
        return Response("", 404)
    return redirect(BASE, 302)


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=int(os.environ.get("PORT", "8000")), threaded=True)
