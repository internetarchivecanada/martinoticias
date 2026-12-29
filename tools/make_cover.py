#!/usr/bin/env python3
"""Make the 1200x630 landing-page cover from real headlines in the index.

Run on a Mac, needs Pillow.  Usage: make_cover.py data/articles.sqlite out.jpg
"""
import calendar
import sqlite3
import sys

from PIL import Image, ImageDraw, ImageFont

db_path, out = sys.argv[1:3]
W, H = 1200, 630
CREAM, INK, GOLD, RED = (252, 250, 245), (23, 35, 58), (201, 162, 39), (156, 47, 26)
GEO = "/System/Library/Fonts/Supplemental/Georgia Bold.ttf"
HEL = "/System/Library/Fonts/HelveticaNeue.ttc"


def font(path, size, index=0):
    return ImageFont.truetype(path, size, index=index)


def wrap(d, text, f, width):
    lines, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if d.textlength(trial, font=f) > width and cur:
            lines.append(cur)
            cur = word
        else:
            cur = trial
    return lines + [cur]


def pick(db, year, word):
    """A mid-length headline about Cuba from one year, the same one on every run."""
    return db.execute("SELECT title, month FROM articles WHERE month/100 = ? AND title LIKE ? "
                      "AND length(title) BETWEEN 45 AND 80 ORDER BY (id * 2654435761) % 1000003 LIMIT 1",
                      (year, "%" + word + "%")).fetchone()


db = sqlite3.connect(db_path)
cards = [c for c in (pick(db, 2013, "cuba"), pick(db, 2017, "cuba"), pick(db, 2021, "cuba")) if c]
total = db.execute("SELECT count(*) FROM articles").fetchone()[0]
im = Image.new("RGB", (W, H), CREAM)
d = ImageDraw.Draw(im)
d.rectangle([0, 0, W, 14], fill=INK)
d.rectangle([0, 14, W, 18], fill=GOLD)
y = 84
for line in wrap(d, "Martí Noticias Explorer", font(GEO, 62), 430):
    d.text((56, y), line, font=font(GEO, 62), fill=INK)
    y += 74
y += 18
blurb = ("News for Cuba from martinoticias.com in Wayback Machine copies: search %s headlines, "
         "browse by year and month, and open each saved page" % format(total, ","))
for line in wrap(d, blurb, font(HEL, 24), 420):
    d.text((56, y), line, font=font(HEL, 24), fill=(80, 88, 96))
    y += 34
top = 70
for title, month in cards:
    d.rectangle([520, top, 1150, top + 142], fill=(255, 255, 255), outline=(205, 210, 216))
    d.rectangle([520, top, 530, top + 142], fill=RED)
    d.text((548, top + 14), "MARTÍ NOTICIAS", font=font(HEL, 17, 1), fill=RED)
    date = "%s %d" % (calendar.month_name[month % 100].upper(), month // 100)
    d.text((1122 - d.textlength(date, font=font(HEL, 17)), top + 14), date, font=font(HEL, 17), fill=(110, 118, 126))
    ty = top + 48
    for line in wrap(d, title, font(GEO, 25), 560)[:2]:
        d.text((548, ty), line, font=font(GEO, 25), fill=INK)
        ty += 34
    top += 158
d.rectangle([56, 548, W - 56, 551], fill=GOLD)
d.text((56, 574), "MARTINOTICIAS.COM · CUBA · FROM THE WAYBACK MACHINE", font=font(HEL, 21, 1), fill=(60, 68, 76))
mark = "INTERNET ARCHIVE"
d.text((W - 56 - d.textlength(mark, font=font(HEL, 21, 1)), 574), mark, font=font(HEL, 21, 1), fill=(60, 68, 76))
im.save(out, quality=92)
