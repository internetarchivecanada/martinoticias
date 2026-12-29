# Martí Noticias Explorer: validation report

- Live: https://wayback-labs.sf.archive.org/martinoticias/
- Repository: https://github.com/internetarchivecanada/martinoticias
- Checked: December 28, 2026, on the local branch `explorer-checks`, served locally. This run covers the redesign.
- Tools: check_design.py; explorer-checks 2026.11.30.1 (axe-core 4.14.1, html5lib, ruff, bandit, pip-audit).
- Pages: front page, a search view, a search with no results, home page over the years, About.

## Summary

| Category | Must fix | Issues filed |
|---|---:|---|
| Accessibility | 0 (2 found and fixed) | |
| Security | 0 | |
| Code validity | 0 | |
| Best practices: missing element | 0 (design items fixed on the branch) | |

## Findings

| What | Category | Where | Issue |
|---|---|---|---|
| The skip link dropped the visitor's search and filters. Fixed. | Accessibility, WCAG 2.4.1 | app/templates/base.html:12 | fixed on the branch |
| After the redesign, at 320 px the two header logos shrank to 18 px and three kinds of standalone link were under 24 px high. Fixed. | Accessibility, WCAG 2.5.8 | app/static/style.css | fixed on the branch |

Seen while testing, not a checker item: during a search, the year buttons showed each
year's total count, not the number of matches. Fixed.

Seen while reviewing the redesign, not checker items: the random story link favoured the
oldest stories (fixed: it now picks one story id first), and chart bars carried a stray
border from the header (fixed).

## Looked at, not failing

Five bandit flags (SQL text and URL opening) were traced and cleared again against the new
code. Hostile search input was tried, including unclosed quotes and stars, which the new
search reads. The redirect from the random story link was traced. Reflow at 320 px, keyboard operation and focus visibility were checked in a browser.

## Not decided, for the owner

- The app runs on Flask's built-in server, as other studio tiles do.

## Could not check

The studio host itself (ports, accounts, TLS). Screen reader and 200% zoom testing were not done by hand.
