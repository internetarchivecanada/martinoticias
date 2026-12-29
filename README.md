# martinoticias — Martí Noticias Explorer

Search the headlines of news stories from [martinoticias.com](https://www.martinoticias.com/)
(Radio and Television Martí, Office of Cuba Broadcasting) that the Wayback Machine saved,
2012 onward, with home page copies back to 2002.
Served at <https://wayback-labs.sf.archive.org/martinoticias/> (Wayback Machine Labs).

## How it was built

- `tools/cdx_pull.py` pulls the Wayback Machine CDX index for `martinoticias.com/content/`
  `martinoticias.com/a/`, and `radiotelevisionmarti.com/a/`
  (where the site lived from late 2018 to 2023), one gzip file per index page. It resumes if stopped.
  It also pulls the index of the site's audio and video hosts into `data/cdx/media/`.
- `tools/fetch_stories.py` reads each saved story page for its title, date, summary, kind
  (news, program, video) and audio or video link, at no more than 40 pages a minute. Stories
  with no headline in their address come first. It resumes if stopped.
- `app/load.py` keeps one row per article number. It uses what was read from the page;
  otherwise the headline comes from the words in the article address and the month is an
  estimate (article numbers rise over time, so a story was published no later than the first
  save of any higher number). A player is offered only for program and video pages, when the
  media index shows the file was saved. Output is SQLite with a full-text index.
- `app/app.py` is a Flask app: search (words, "phrases", word* endings), year and month charts,
  kinds of story, programs, players, home page pictures, About, sitemap. The pages use no JavaScript; `app/static/style.css` follows the look of
  martinoticias.com.
- `tools/home_shots.py` takes the home page pictures in `app/static/home/` (needs Playwright).
- `tools/make_cover.py` draws the tile's cover (the image lives in the `waybacklabs` repo).

Built in December 2026 by Claude (Anthropic), working in Claude Code at the direction of
Mark Graham (Internet Archive).

## Rebuild the data

Data stays in `data/`, untracked.

    python3 tools/cdx_pull.py data/cdx
    python3 tools/fetch_stories.py data/cdx data/stories.sqlite    # days; safe to stop and restart
    python3 app/load.py data/cdx data/articles.sqlite data/stories.sqlite

## Run it on your own Mac

    python3 -m venv app/venv && app/venv/bin/pip install -r app/requirements.txt
    BASE_PATH=/ PORT=8765 app/venv/bin/python app/app.py

## Deploy

See DEPLOY.md in the `waybacklabs` repository.
