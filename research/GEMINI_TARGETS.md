# Hackforge — Gemini targets (wave 3+ future scans)

Discovered 2026-12-05 from CAPCOM's feed list (`gemini://gemini.circumlunar.space/capcom/feeds.txt`,
~100 feeds, fetched over TLS :1965 with `forge/gemini.py`). CAPCOM's list has no dates, so
"most active" = **latest entry date found in each feed** (atom/rss `<updated>`/`<published>`
tags, plus ISO dates on gemlog index pages). All 30 sampled feeds fetched live; status 20
unless noted.

## The 10 most active gemlogs — future scan targets

| # | Latest post | Feed size | Gemlog | URL |
|---|------------|-----------|--------|-----|
| 1 | 2026-12-05 | 92 entries | TuxMachines | `gemini://gemini.tuxmachines.org/feed.xml` |
| 2 | 2026-12-04 | 337 entries | foo.zone gemfeed (aggregator) | `gemini://foo.zone/gemfeed/atom.xml` |
| 3 | 2026-12-03 | 22 entries | idiomdrottning | `gemini://idiomdrottning.org/atom.xml` |
| 4 | 2026-12-02 | 470 entries | freeshell.de gemlog (aggregator) | `gemini://freeshell.de/gemlog/atom.xml` |
| 5 | 2026-11-30 | 11 entries | Solderpunk's zaibatsu (CAPCOM author) | `gemini://zaibatsu.circumlunar.space/~solderpunk/gemlog/atom.xml` |
| 6 | 2026-11-25 | 246 entries | rawtext.club ~deerbard deerlog | `gemini://rawtext.club/~deerbard/deerlog.gmi` |
| 7 | 2026-11-16 | 24 entries | skyjake.fi | `gemini://skyjake.fi/gemlog/atom.xml` |
| 8 | 2026-11-11 | 36 entries | cyberbot.space | `gemini://gemini.cyberbot.space/gemlog/atom.xml` |
| 9 | 2026-10-28 | 154 entries | gemi.dev (jsreed5) | `gemini://gemi.dev/gemlog/` |
| 10 | 2026-10-23 | 39 entries | tobykurien.com | `gemini://tobykurien.com/` |

Honourable mentions (active but outside the top 10): `gemini://spool-five.com/gemlog/atom.xml`
(2026-10-12, already in SECRETS.md §1), `gemini://gemini.circumlunar.space/users/adiabatic/atom.xml`
(2026-10-04, 575 entries — huge), `gemini://republic.circumlunar.space/users/dbane/gemlog/atom.xml`
(2026-08-22).

## Dead / flaky this run

- DNS/connect fail: `ghostze.ro`, `hugeping.tk` (tk domain gone), `smellsbad.com`,
  `tsyesika.se`, `moddedbear.xyz`, `warmedal.se`, `capsule.usebox.net`, `auragem.letz.dev`
- Status 51 (bad request — host wants a different vhost/path): `benjaminja.com`,
  `blog.schmidhuberj.de`, `thrig.me`
- Note: feeds.txt itself contains stale entries; ~1/3 of a sample didn't answer. Re-verify
  before queuing a wave.

## How to scan them

`forge scan gemini://...` works end-to-end since 2026-12-05 (forge/gemini.py client +
gemini branch in recon/probes; attack snippets get a socket/ssl hint). Suggested wave 4:
one `targets/gemini-wave4.txt` with the top 5 from the table above plus CAPCOM itself
(`gemini://gemini.circumlunar.space/capcom/` — already scanned via the mozz gateway in
wave 3; a direct gemini:// scan is the honest version).

Caveat: probes for gemini are capsule-surface probes (size, links, TLS cert, gemtext
hygiene) — no headers/cookies/forms exist on gemini, so scores will cluster high (90+);
the interesting signal there is the LLM attack phase and the link graph, not probe score.