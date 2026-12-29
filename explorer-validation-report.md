# Martí Noticias Explorer: validation report

- Live: https://wayback-labs.sf.archive.org/martinoticias/
- Repository: https://github.com/internetarchivecanada/martinoticias
- Checked: December 28, 2026, commit 37dc1de on the local branch `explorer-checks`, served locally.
- Tools: check_design.py; explorer-checks 2026.11.30.1 (axe-core 4.14.1, html5lib, ruff, bandit, pip-audit).
- Pages: front page, a search view, home page over the years, About.

## Summary

| Category | Must fix | Issues filed |
|---|---:|---|
| Accessibility | 1 | not filed |
| Security | 0 | |
| Code validity | 0 | |
| Best practices: missing element | 0 (design items fixed on the branch) | |

## Findings

| What | Category | Where | Issue |
|---|---|---|---|
| The skip link drops the visitor's search and filters | Accessibility, WCAG 2.4.1 | app/templates/base.html:12 | not filed |

Seen while testing, not a checker item: during a search, the year buttons still show each
year's total count, not the number of matches.

## Looked at, not failing

Four bandit flags (SQL text and URL opening) were traced and cleared. Hostile search input
was tried. Reflow at 320 px, keyboard operation and focus visibility were checked in a browser.

## Not decided, for the owner

- The app runs on Flask's built-in server, as other studio tiles do.
- Repository topic `democracys-library` and website link are not set.

## Could not check

The studio host itself (ports, accounts, TLS). Screen reader and 200% zoom testing were not done by hand.
