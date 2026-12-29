# Security and accessibility checks

**Status: passing.** All three checks passed on 2026-12-28 at commit `4e0b95f1af`. Nothing is open. Advisory items below are optional.

| | |
|---|---|
| Explorer | https://github.com/internetarchivecanada/martinoticias |
| Commit | `4e0b95f1af` on `explorer-checks` |
| Date | 2026-12-28 |
| Pages checked | `./`, `./?q=apag*&year=2024`, `./?q=%22damas+de+blanco%22`, `./?q=zzzzqq`, `front-pages`, `about` |
| Served from | http://127.0.0.1:8766/ |
| Live site (headers) | https://wayback-labs.sf.archive.org/martinoticias/ |
| Standard | WCAG 2.2 Level AA |
| Security references | OWASP Top 10:2025 and ASVS 5.0.0 |
| Tools | axe-core 4.14.1, html5lib, ruff, bandit, pip-audit, headless Chromium |
| Reviewed by | Claude (claude-fable-5-2) via the explorer-checks skill |
| Skill version | 2026.11.30.1 |

## Summary

| Check | Result | Must fix | Needs review | Advisory |
|---|---|---:|---:|---:|
| Code validity | Pass | 0 | 0 | 0 |
| Code security | Pass | 0 | 0 | 3 |
| Accessibility (WCAG 2.2 AA) | Pass | 0 | 0 | 0 |

## Standards met

Checked December 28, 2026 at commit `4e0b95f1af`, on the pages listed above:

- **WCAG 2.2 Level AA**: every Level A and AA success criterion, by automated tests and a manual review of each criterion (checklists under each check below).
- **WCAG 2.1 Level AA** and **WCAG 2.0 Level AA**, which WCAG 2.2 includes. 4.1.1 Parsing, dropped from 2.2 but still in 2.0 and 2.1, is covered by the code validity check (no HTML parse errors, no duplicate ids).
- These are the web content requirements of **Section 508** (US federal; WCAG 2.0 AA) and **EN 301 549** clause 9 (WCAG 2.1 AA).
- Security was checked against the OWASP Top 10:2025 risks and ASVS 5.0.0 chapters that apply to an explorer; each finding and checklist item names its category. That is not an ASVS verification at any level.

## What a pass means

Each check combines automated tools with a review of the code and pages against a written checklist. A pass means neither found anything open on the date and commit above. The standards are met as far as those checks can establish: it is a self-assessment, not third-party certification. Automated testing finds a minority of accessibility barriers. Testing with people who use assistive technology is still worth doing, and a change to the explorer needs a re-run.

## Code validity

No open items.

## Code security

No open items.

<details><summary>Manual checklist (14 pass, 0 fail, 7 n/a)</summary>

| Item | Result | Note |
|---|---|---|
| No secrets | pass | No credentials in the code; no secret key is used. |
| Untrusted data is escaped | pass | Jinja autoescaping; marked() escapes every piece of a headline and adds only its own <mark> tags; a <script> search term came back escaped. |
| URLs from data are safe | pass | Links from data always start with https://web.archive.org/web/. |
| Harvested data is validated | pass | load.py requires a 14-digit timestamp and the article path pattern. |
| Third-party code is pinned | pass | The repository loads no third-party code; the studio server adds its own analytics tags. |
| No mixed content | pass | Nothing is loaded over http. |
| Dependencies are pinned and maintained | pass | The four direct packages are pinned; their own dependencies are not. |
| Dependencies have no known vulnerabilities | pass | pip-audit reported nothing. |
| Third parties a visitor's browser contacts | pass | Only apollo.archive.org (the studio's analytics). |
| What Pages publishes | n/a | Not served by GitHub Pages. |
| Server input is validated | pass | Numbers are range-checked; only letters and digits from a search reach the full-text query, each inside quotes; all SQL values are bound. |
| Response headers reflect no CR or LF | pass | Unknown paths redirect to a fixed address. /random redirects to a web.archive.org address built from a stored timestamp and address that load.py validated when it built the index. |
| Configuration is safe to serve | pass | Debug off, listens on 127.0.0.1. It runs Flask's built-in server, as other studio tiles do. |
| Errors are handled and do not leak | pass | Unclosed quotes, stars, search operators, NUL, a script tag, 5,000 characters and out-of-range numbers all answered 200. |
| Commands built from data | pass | The app runs no commands. tools/home_shots.py, run by hand, calls sips with fixed arguments and file names made from a constant list of years. |
| Who can write | n/a | Read-only. |
| Fetches of submitted URLs | n/a | No submitted URLs. |
| Scope of writes | n/a | No uploads. |
| Limits | n/a | No queue. |
| Model output is untrusted | n/a | No model. |
| Models are pinned | n/a | No model. |

</details>

<details><summary>Cleared on review (5)</summary>

| Id | Item | Where | Why cleared |
|---|---|---|---|
| `S-1e9b43` | Possible SQL injection vector through string-based query construction. | `app/app.py:131` | The SQL text is built only from fixed strings in app.py; every visitor value is a bound ? parameter, and the sort direction is 'ASC' or 'DESC' chosen in code. |
| `S-894b39` | Possible SQL injection vector through string-based query construction. | `app/app.py:143` | The SQL text is built only from fixed strings in app.py; every visitor value is a bound ? parameter, and the sort direction is 'ASC' or 'DESC' chosen in code. |
| `S-6b6793` | Possible SQL injection vector through string-based query construction. | `app/app.py:145` | The SQL text is built only from fixed strings in app.py; every visitor value is a bound ? parameter, and the sort direction is 'ASC' or 'DESC' chosen in code. |
| `S-4d6f3d` | Possible SQL injection vector through string-based query construction. | `app/app.py:146` | The SQL text is built only from fixed strings in app.py; every visitor value is a bound ? parameter, and the sort direction is 'ASC' or 'DESC' chosen in code. |
| `S-0855ad` | Audit url open for permitted schemes. Allowing use of file:/ or custom schemes is often unexpected. | `tools/cdx_pull.py:26` | tools/cdx_pull.py builds the URL from the constant https://web.archive.org CDX address; no visitor input, and the script is run by hand. |

</details>

## Accessibility (WCAG 2.2 AA)

No open items.

<details><summary>Manual checklist (34 pass, 0 fail, 17 n/a)</summary>

| Item | Result | Note |
|---|---|---|
| 1.1.1 Non-text content | pass | Logos have alt text naming their link. Each yearly home page picture has empty alt because it sits inside a link whose text gives the year and the date saved. Chart bars are hidden from assistive technology; every count is in text. |
| 1.3.1 Info and relationships | pass | h1, h2, lists, nav landmarks with names, labelled form controls. |
| 1.3.2 Meaningful sequence | pass | DOM order matches what is seen. |
| 1.4.1 Use of color | pass | The current year and month carry aria-current and an underlined label as well as the red bar (underline and a thicker border on small screens). Links inside sentences are underlined. |
| 1.4.11 Non-text contrast | pass | Input borders and focus outlines are over 3:1. |
| 1.4.4 Resize text / 1.4.12 Text spacing | pass | Text wraps and reflows; nothing has a fixed height. |
| 1.4.10 Reflow | pass | Measured at 320 px on the landing, results, home page gallery and About pages: scroll width 320 on each. |
| 1.4.3 Contrast (minimum) | pass | axe-core reported no contrast failures; no text on images or gradients. |
| 2.4.4 Link purpose | pass | Story links are their headlines; each All saved copies link carries the headline in hidden text; year, month and pager links sit in named nav regions; the random link says it picks at random. |
| 2.4.6 Headings and labels | pass | Headings and labels describe their sections and inputs. |
| 3.1.1 Language of page | pass | lang=en, with lang=es on each headline. |
| 3.1.2 Language of parts | pass | lang=en, with lang=es on each headline. |
| 2.1.1 Keyboard | pass | Only native links, one search input and one button; tabbed through the results page. |
| 2.1.2 No keyboard trap | pass | Only native links, one search input and one button; tabbed through the results page. |
| 2.4.3 Focus order | pass | Only native links, one search input and one button; tabbed through the results page. |
| 4.1.2 Name, role, value | pass | Only native links, one search input and one button; tabbed through the results page. |
| 2.4.1 Bypass blocks | pass | Skip link tested on /?q=cuba&year=2024: it lands on #main with the search kept. Landmarks are present. |
| 2.4.7 Focus visible | pass | 3 px outline on focus, seen in the browser on the skip link and filter links; a light outline on the dark strip and footer; no sticky header or footer. |
| 2.4.11 Focus not obscured | pass | 3 px outline on focus, seen in the browser on the skip link and filter links; a light outline on the dark strip and footer; no sticky header or footer. |
| 2.5.8 Target size | pass | Measured at 320 px: every link outside a sentence is at least 24 px high, and the logos are 30 px. The only smaller targets are links inside sentences. |
| 1.4.13 Content on hover or focus | n/a | No hover or focus popups. |
| 2.2.2 Pause, stop, hide | n/a | Nothing moves or auto-updates. |
| 2.3.1 Three flashes or below threshold | n/a | Nothing moves or auto-updates. |
| 3.2.2 On input | pass | Nothing changes until Search is pressed or a link is followed. |
| 3.2.1 On focus | pass | Nothing changes until Search is pressed or a link is followed. |
| 3.3.2 Labels or instructions | pass | Every control has a visible label. |
| 2.5.3 Label in name | pass | Every control has a visible label. |
| 4.1.3 Status messages | n/a | Results arrive as a full page load, so there is no live status change. |
| 1.2.2 Captions | n/a | No audio or video in the explorer. |
| 1.2.3 / 1.2.5 Audio description | n/a | No audio or video in the explorer. |
| 1.4.2 Audio control | n/a | No audio or video in the explorer. |
| 1.3.3 Sensory characteristics | pass | No instruction depends on shape, colour or position; works in either orientation. |
| 1.3.4 Orientation | pass | No instruction depends on shape, colour or position; works in either orientation. |
| 1.3.5 Identify input purpose | n/a | No fields for the visitor's own details. |
| 1.4.5 Images of text | pass | Text is text. The yearly home page pictures show how the site looked, which a picture is essential for. |
| 2.1.4 Character key shortcuts | n/a | No shortcuts, time limits, gestures, motion or dragging. |
| 2.2.1 Timing adjustable | n/a | No shortcuts, time limits, gestures, motion or dragging. |
| 2.5.1 Pointer gestures | n/a | No shortcuts, time limits, gestures, motion or dragging. |
| 2.5.4 Motion actuation | n/a | No shortcuts, time limits, gestures, motion or dragging. |
| 2.5.7 Dragging movements | n/a | No shortcuts, time limits, gestures, motion or dragging. |
| 2.5.2 Pointer cancellation | pass | Native controls act on release. |
| 2.4.2 Page titled | pass | Titles name each view; navigation, search and a sitemap; same header and Feedback? on every page. |
| 2.4.5 Multiple ways | pass | Titles name each view; navigation, search and a sitemap; same header and Feedback? on every page. |
| 3.2.3 Consistent navigation | pass | Titles name each view; navigation, search and a sitemap; same header and Feedback? on every page. |
| 3.2.4 Consistent identification | pass | Titles name each view; navigation, search and a sitemap; same header and Feedback? on every page. |
| 3.2.6 Consistent help | pass | Titles name each view; navigation, search and a sitemap; same header and Feedback? on every page. |
| 3.3.1 Error identification | pass | An empty result says '0 stories' in the heading and says what to try. |
| 3.3.3 Error suggestion | n/a | Read-only; no submissions, processes or sign-in. |
| 3.3.4 Error prevention (legal, financial, data) | n/a | Read-only; no submissions, processes or sign-in. |
| 3.3.7 Redundant entry | n/a | Read-only; no submissions, processes or sign-in. |
| 3.3.8 Accessible authentication (minimum) | n/a | Read-only; no submissions, processes or sign-in. |

</details>

## Advisory (3)

Optional. These items never block a pass.

| Id | Check | Item | Where | Reference | Suggestion |
|---|---|---|---|---|---|
| `S-e07735` | security | Consider possible security implications associated with the subprocess module. | `tools/home_shots.py:10` |  | See https://bandit.readthedocs.io/en/1.9.4/blacklists/blacklist_imports.html#b404-import-subprocess. If the flagged input can never come from outside (say why in the review), clear it. |
| `S-11baae` | security | Starting a process with a partial executable path | `tools/home_shots.py:41` | A05:2025 · ASVS V1 | See https://bandit.readthedocs.io/en/1.9.4/plugins/b607_start_process_with_partial_path.html. If the flagged input can never come from outside (say why in the review), clear it. |
| `S-6fea5a` | security | subprocess call - check for execution of untrusted input. | `tools/home_shots.py:41` | A05:2025 · ASVS V1 | See https://bandit.readthedocs.io/en/1.9.4/plugins/b603_subprocess_without_shell_equals_true.html. If the flagged input can never come from outside (say why in the review), clear it. |

<!-- explorer-checks:state {"passing": true, "date": "2026-12-28", "commit": "4e0b95f1af8f67abcb730811bb54f74bfd956819", "open": [], "titles": {}} -->
