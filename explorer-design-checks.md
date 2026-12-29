# Explorer design checks

**Checked December 28, 2026** for internetarchivecanada/martinoticias against the explorer best practices ([internetarchivecanada/Documentation-Explorer-Best-Practices](https://github.com/internetarchivecanada/Documentation-Explorer-Best-Practices)).

**Status: open items.** 2 missing. 15 to look at by eye. 0 optional to decide.

**This report covers the design elements only.** Accessibility, security and code validity are in their own report, [security-accessibility-checks.md](security-accessibility-checks.md).

## Basis

| | Item | Detail |
|---|---|---|
| look | Best-practices guide | changed since these checks were written: README.md (now 1804658, 2026-11-14); docs/explorer-elements.md (now 1804658, 2026-11-14). Read the change and update check_design.py if a requirement moved. |

## Repository

| | Item | Detail |
|---|---|---|
| pass | Repository description | Martí Noticias Explorer: news stories from martinoticias.com (Radio Televisión Martí) saved by the Wayback Machine. Wayback Machine Labs. |
| look | Topic labels (suggestion) | suggested, not required: none of democracys-library, explorers, collections, documentation, qc, tools. Setting topics needs admin or maintain access |
| pass | Public | public |
| look | GitHub Pages | not turned on: turn it on to publish |
| look | Website link on the repository | none set: put the live address in About → Website |
| look | README: what it does | no heading, but it opens with: Search the headlines of news stories from [martinoticias.com](https://www.martinoticias.co… |
| pass | README: how it was built | heading “how it was built” |
| pass | README: how to use it | heading “run it on your own mac” |

## Requirements on the page

| | Item | Detail |
|---|---|---|
| pass | Title: <title> | Martí Noticias Explorer |
| pass | Title: visible <h1> | Martí Noticias Explorer |
| pass | Brief description | Search the headlines of news stories from martinoticias.com, the Radio and Television Mart… |
| pass | About page | app/templates/about.html |
| look | About: source of materials | names wayback machine, archive.org, internet archive, democracy's library: check it says where the items come from |
| look | About: dates covered | mentions 2002, 2018, 2023, 2026: check these are the dates the material covers |
| look | About: topics covered | if applicable: read the About page |
| look | About: when the numbers were taken | …d video are not searched. When the numbers were taken The counts are from the Wayback Ma…: check the date is current |
| look | About: what is left out | …rs for the oldest stories. What is left out Stories at the site's addresses fr…: check it covers what a reader would expect |
| pass | Link to the Internet Archive | https://archive.org/ |
| look | Links to the collections | 53 link(s), e.g. https://archive.org/details/democracys-library: check every source collection is linked |
| pass | Internet Archive logo | alt “Internet Archive” |
| pass | Feedback? mailto | info@archive.org, subject “Democracy's Library Explorer” |
| pass | Nothing about the code on the page | no GitHub mention or link |
| look | About: what it is written in | …{% extends "base.html" %} {% block title %}About · Martí…: check it names the language and tools |
| pass | No security or validity claims | none on the page |
| look | Accessibility statement | none yet: the accessibility checker adds it once it passes; repeat it on the About page |
| pass | Last updated | footer <time datetime="2026-12-28T18:55-08:00"> |
| pass | Democracy's Library logo | alt “Democracy's Library” |
| FAIL | Accessibility and security report | no security-accessibility-checks.md: run /explorer-checks |

## Optional elements

| | Item | Detail |
|---|---|---|
| look | Disclaimer | …s Library at the Internet Archive; not an official publication of Radio and Televisio…: check it reads right |
| look | Source credit in the footer | footer links https://archive.org/details/democracys-library: check it reads right |
| skip | See also | declined: no related explorer |
| FAIL | Why the archive matters | wanted, not on the page yet: a sentence on why the archived copy matters, e.g. the original is gone (text approved 2026-12-28) |
| pass | Wayback Labs listing | owner will tell Mark Graham: already listed on Wayback Labs |

Decisions about optional elements are in `explorer-design.json`.

## Notes from reading the page

- **Why the archive matters:** the approved sentence is on the About page. The script looks
  for phrases such as "only copy", so it still reports this item as missing.
- **Dates covered, sources, what is left out:** read on the About page; they match the data.
- **Source credit:** "part of Democracy's Library" was added to the approved sentence, as the
  checker's shape for a Democracy's Library project asks.
- This report covers design elements only. Accessibility, security and code validity are in
  `security-accessibility-checks.md`.
