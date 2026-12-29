# Security and accessibility checks

**Status: not passing.** 1 of 3 checks have open items. Each one below has a recommended fix. Make the fixes, then re-run the explorer-checks skill. This file is replaced on every run.

| | |
|---|---|
| Explorer | https://github.com/internetarchivecanada/martinoticias |
| Commit | `37dc1de9f9` on `explorer-checks` |
| Date | 2026-12-28 |
| Pages checked | `./`, `./?q=apagon&year=2024`, `front-pages`, `about` |
| Served from | http://127.0.0.1:8765/ |
| Live site (headers) | https://wayback-labs.sf.archive.org/martinoticias/ |
| Standard | WCAG 2.2 Level AA |
| Security references | OWASP Top 10:2025 and ASVS 5.0.0 |
| Tools | axe-core 4.14.1, html5lib, ruff, bandit, pip-audit, headless Chromium |
| Reviewed by | Claude (claude-sonnet-5-6) via the explorer-checks skill |
| Skill version | 2026.11.30.1 |

## Summary

| Check | Result | Must fix | Needs review | Advisory |
|---|---|---:|---:|---:|
| Code validity | Pass | 0 | 0 | 0 |
| Code security | Pass | 0 | 0 | 0 |
| Accessibility (WCAG 2.2 AA) | **Not passing** | 1 | 0 | 0 |

## What a pass means

Each check combines automated tools with a review of the code and pages against a written checklist. A pass means neither found anything open on the date and commit above. The standards are met as far as those checks can establish: it is a self-assessment, not third-party certification. Automated testing finds a minority of accessibility barriers. Testing with people who use assistive technology is still worth doing, and a change to the explorer needs a re-run.

## Code validity

No open items.

## Code security

No open items.

<details><summary>Manual checklist (13 pass, 0 fail, 8 n/a)</summary>

| Item | Result | Note |
|---|---|---|
| No secrets | pass | No credentials in the code; no secret key is used. |
| Untrusted data is escaped | pass | Jinja autoescaping; a <script> search term came back escaped. |
| URLs from data are safe | pass | Links from data always start with https://web.archive.org/web/. |
| Harvested data is validated | pass | load.py requires a 14-digit timestamp and the article path pattern. |
| Third-party code is pinned | pass | The repository loads no third-party code; the studio server adds its own analytics tags. |
| No mixed content | pass | Nothing is loaded over http. |
| Dependencies are pinned and maintained | pass | The four direct packages are pinned; their own dependencies are not. |
| Dependencies have no known vulnerabilities | pass | pip-audit reported nothing. |
| Third parties a visitor's browser contacts | pass | Only apollo.archive.org (the studio's analytics). |
| What Pages publishes | n/a | Not served by GitHub Pages. |
| Server input is validated | pass | Numbers are range-checked, search words are quoted, all SQL values bound. |
| Response headers reflect no CR or LF | pass | The only redirect goes to a fixed address. |
| Configuration is safe to serve | pass | Debug off, listens on 127.0.0.1. It runs Flask's built-in server, as other studio tiles do. |
| Errors are handled and do not leak | pass | Quotes, operators, NUL and huge page numbers all answered 200. |
| Commands built from data | n/a | No subprocess calls. |
| Who can write | n/a | Read-only. |
| Fetches of submitted URLs | n/a | No submitted URLs. |
| Scope of writes | n/a | No uploads. |
| Limits | n/a | No queue. |
| Model output is untrusted | n/a | No model. |
| Models are pinned | n/a | No model. |

</details>

<details><summary>Cleared on review (4)</summary>

| Id | Item | Where | Why cleared |
|---|---|---|---|
| `S-894b39` | Possible SQL injection vector through string-based query construction. | `app/app.py:91` | The SQL text is built only from fixed strings in app.py; every visitor value is a bound ? parameter, and the sort direction is 'ASC' or 'DESC' chosen in code. |
| `S-6b6793` | Possible SQL injection vector through string-based query construction. | `app/app.py:93` | The SQL text is built only from fixed strings in app.py; every visitor value is a bound ? parameter, and the sort direction is 'ASC' or 'DESC' chosen in code. |
| `S-4d6f3d` | Possible SQL injection vector through string-based query construction. | `app/app.py:94` | The SQL text is built only from fixed strings in app.py; every visitor value is a bound ? parameter, and the sort direction is 'ASC' or 'DESC' chosen in code. |
| `S-0855ad` | Audit url open for permitted schemes. Allowing use of file:/ or custom schemes is often unexpected. | `tools/cdx_pull.py:26` | tools/cdx_pull.py builds the URL from the constant https://web.archive.org CDX address; no visitor input, and the script is run by hand. |

</details>

## Accessibility (WCAG 2.2 AA)

### `A-c9892b` The skip link drops the visitor's search and filters

- **Must fix** · found by review · WCAG 2.4.1
- **Where:** `app/templates/base.html:12`

```text
On /?q=cuba&year=2024, activating 'Skip to content' loaded /#main: the unfiltered front page.
```

**Recommended fix:** Keep the query string: href="{{ request.full_path.lstrip('/').rstrip('?') or './' }}#main".

<details><summary>Manual checklist (33 pass, 1 fail, 17 n/a)</summary>

| Item | Result | Note |
|---|---|---|
| 1.1.1 Non-text content | pass | Logos have alt text naming their link; no other images or charts. |
| 1.3.1 Info and relationships | pass | h1, h2, lists, nav landmarks with names, labelled form controls. |
| 1.3.2 Meaningful sequence | pass | DOM order matches what is seen. |
| 1.4.1 Use of color | pass | The current year and month are inverted (dark fill), not only a hue change, and carry aria-current. |
| 1.4.11 Non-text contrast | pass | Input borders and focus outlines are over 3:1. |
| 1.4.4 Resize text / 1.4.12 Text spacing | pass | Text wraps and reflows; nothing has a fixed height. |
| 1.4.10 Reflow | pass | Measured at 320 px: scroll width 320. |
| 1.4.3 Contrast (minimum) | pass | axe-core reported no contrast failures; no text on images or gradients. |
| 2.4.4 Link purpose | pass | Story links are their headlines; year, month and pager links sit in named nav regions. |
| 2.4.6 Headings and labels | pass | Headings and labels describe their sections and inputs. |
| 3.1.1 Language of page | pass | lang=en, with lang=es on each headline. |
| 3.1.2 Language of parts | pass | lang=en, with lang=es on each headline. |
| 2.1.1 Keyboard | pass | Only native links, inputs, selects and a button. |
| 2.1.2 No keyboard trap | pass | Only native links, inputs, selects and a button. |
| 2.4.3 Focus order | pass | Only native links, inputs, selects and a button. |
| 4.1.2 Name, role, value | pass | Only native links, inputs, selects and a button. |
| 2.4.1 Bypass blocks | fail | A skip link exists, but on a search or year view it reloads the page without the search. |
| 2.4.7 Focus visible | pass | Visible outline on focus, seen in the browser; no sticky header or footer. |
| 2.4.11 Focus not obscured | pass | Visible outline on focus, seen in the browser; no sticky header or footer. |
| 2.5.8 Target size | pass | Buttons and tiles are over 24 px; smaller links are inline in text or spaced apart. |
| 1.4.13 Content on hover or focus | n/a | No hover or focus popups. |
| 2.2.2 Pause, stop, hide | n/a | Nothing moves or auto-updates. |
| 2.3.1 Three flashes or below threshold | n/a | Nothing moves or auto-updates. |
| 3.2.2 On input | pass | Selects change nothing until Search is pressed. |
| 3.2.1 On focus | pass | Selects change nothing until Search is pressed. |
| 3.3.2 Labels or instructions | pass | Every control has a visible label. |
| 2.5.3 Label in name | pass | Every control has a visible label. |
| 4.1.3 Status messages | n/a | Results arrive as a full page load, so there is no live status change. |
| 1.2.2 Captions | n/a | No audio or video in the explorer. |
| 1.2.3 / 1.2.5 Audio description | n/a | No audio or video in the explorer. |
| 1.4.2 Audio control | n/a | No audio or video in the explorer. |
| 1.3.3 Sensory characteristics | pass | No instruction depends on shape, colour or position; works in either orientation. |
| 1.3.4 Orientation | pass | No instruction depends on shape, colour or position; works in either orientation. |
| 1.3.5 Identify input purpose | n/a | No fields for the visitor's own details. |
| 1.4.5 Images of text | pass | Text is text. |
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
| 3.3.1 Error identification | pass | An empty result says '0 stories' in text. |
| 3.3.3 Error suggestion | n/a | Read-only; no submissions, processes or sign-in. |
| 3.3.4 Error prevention (legal, financial, data) | n/a | Read-only; no submissions, processes or sign-in. |
| 3.3.7 Redundant entry | n/a | Read-only; no submissions, processes or sign-in. |
| 3.3.8 Accessible authentication (minimum) | n/a | Read-only; no submissions, processes or sign-in. |

</details>

<!-- explorer-checks:state {"passing": false, "date": "2026-12-28", "commit": "37dc1de9f9754cd4edf368b6e27463935d060a57", "open": ["A-c9892b"], "titles": {"A-c9892b": "The skip link drops the visitor's search and filters"}} -->
