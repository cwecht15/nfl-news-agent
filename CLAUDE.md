# NFL News Agent

## Quick Start

```bash
# Run news pipeline manually (no YouTube — that's a separate tool now)
C:\Users\cwech\anaconda3\envs\nfl_agent\python.exe scripts\run_daily.py

# Collect YouTube transcripts (local-only — yt-dlp doesn't work on CI)
C:\Users\cwech\anaconda3\envs\nfl_agent\python.exe scripts\collect_youtube.py

# Collect NFL podcast episodes (RSS; transcript-tag first, show-notes fallback —
# no Whisper, CI-safe). Feeds in config/sources.yaml under `podcasts:`.
C:\Users\cwech\anaconda3\envs\nfl_agent\python.exe scripts\collect_podcasts.py
# Re-resolve podcast feed URLs from the iTunes API (after editing the name list)
C:\Users\cwech\anaconda3\envs\nfl_agent\python.exe scripts\resolve_podcast_feeds.py

# Collect X/Twitter insider-list tweets (TwitterAPI.io; CI-safe). Routine
# collection is cloud-only via the daily pipeline — this is for manual backfill.
C:\Users\cwech\anaconda3\envs\nfl_agent\python.exe scripts\collect_twitter.py

# Auto YT catch-up: fills in missing days since last run, captions-only,
# then git-pushes to master. Driven by NFL_News_Agent_YT_Backfill task.
C:\Users\cwech\anaconda3\envs\nfl_agent\python.exe scripts\auto_backfill_youtube.py
# Register the auto-catch-up task (default 05:30 daily; admin shell)
C:\Users\cwech\anaconda3\envs\nfl_agent\python.exe scripts\setup_scheduler.py create-yt

# Local report with the YouTube section attached (run collect_youtube first)
C:\Users\cwech\anaconda3\envs\nfl_agent\python.exe scripts\run_daily.py --include-yt-section

# Re-stamp a prior day's report after a logic change
C:\Users\cwech\anaconda3\envs\nfl_agent\python.exe scripts\run_daily.py --date 2026-04-30

# Launch dashboard
Launch_Dashboard.bat

# Snapshot projections only
C:\Users\cwech\anaconda3\envs\nfl_agent\python.exe scripts\snapshot_projections.py

# Scrape depth charts only
C:\Users\cwech\anaconda3\envs\nfl_agent\python.exe collectors\depth_chart_collector.py

# Check transaction reconciliation
C:\Users\cwech\anaconda3\envs\nfl_agent\python.exe scripts\transaction_reconciler.py

# --- In-season only (config/settings.yaml -> season.phase: in_season) ---
# Weekly projection sheets: dry run (season/week/counts/active sheet) or real snapshot
C:\Users\cwech\anaconda3\envs\nfl_agent\python.exe scripts\snapshot_weekly_projections.py --dry-run --sheet both
# nflverse roster snapshot + diff vs previous
C:\Users\cwech\anaconda3\envs\nfl_agent\python.exe collectors\nflverse_roster_collector.py
# Injury report tracker (team sites -> RotoWire -> NFL.com), merges into data/injuries/<season>/wkNN.json
C:\Users\cwech\anaconda3\envs\nfl_agent\python.exe collectors\injury_report_collector.py
# Rebuild roster state from the event ledger; classify a headline
C:\Users\cwech\anaconda3\envs\nfl_agent\python.exe -m processing.roster_events --rebuild
C:\Users\cwech\anaconda3\envs\nfl_agent\python.exe -m processing.roster_events --classify "Bills placed RB Ray Davis on injured reserve"
# Projection audit ("right guys projected?") against the active weekly sheet
C:\Users\cwech\anaconda3\envs\nfl_agent\python.exe -m processing.projection_audit
# Afternoon update (transactions + nflverse + OurLads + injuries + inactives + audit, report updated in place; no LLM)
C:\Users\cwech\anaconda3\envs\nfl_agent\python.exe scripts\run_afternoon.py
# Game-day mode: ESPN inactives + audit + report refresh only (what .github/workflows/inactives.yml runs)
C:\Users\cwech\anaconda3\envs\nfl_agent\python.exe scripts\run_afternoon.py --inactives-only
# Injury refresh: injury report + audit + report refresh only (what .github/workflows/injuries.yml runs)
C:\Users\cwech\anaconda3\envs\nfl_agent\python.exe scripts\run_afternoon.py --injuries-only
# On-demand refresh of just the fast-moving sources (what refresh.yml runs; dashboard Refresh buttons)
C:\Users\cwech\anaconda3\envs\nfl_agent\python.exe scripts\run_afternoon.py --only roster,transactions
C:\Users\cwech\anaconda3\envs\nfl_agent\python.exe scripts\run_afternoon.py --only all
# Register the Wed-Sat afternoon injury dispatch task (admin shell)
C:\Users\cwech\anaconda3\envs\nfl_agent\python.exe scripts\setup_scheduler.py create-injuries

# Refresh on demand: dispatches injuries.yml + inactives.yml (injury report /
# designations, elevations, inactives). Desktop shortcut = Ctrl+Alt+N.
scripts\refresh_now.bat
C:\Users\cwech\anaconda3\envs\nfl_agent\python.exe scripts\setup_scheduler.py shortcut
# Practice-squad elevations from ESPN's transaction feed (no key; the only source that carries them)
C:\Users\cwech\anaconda3\envs\nfl_agent\python.exe collectors\espn_transactions_collector.py
# Poll inactives directly (--all polls every game of the week; --season/--week/--event for debugging)
C:\Users\cwech\anaconda3\envs\nfl_agent\python.exe collectors\inactives_collector.py --all
# Market lines + prop movement (reads the NFL Odds project's sheets; no betting API)
C:\Users\cwech\anaconda3\envs\nfl_agent\python.exe -m collectors.odds_collector --dry-run
# Direct Odds API (key ODDS_API_KEY in .env): quota (free), game lines (9 credits; --dry-run = 0),
# and the NFL Odds props pull (dispatches cwecht15/nfl-odds pull-sportsbook.yml; budget-gated)
C:\Users\cwech\anaconda3\envs\nfl_agent\python.exe collectors\odds_api.py --quota
C:\Users\cwech\anaconda3\envs\nfl_agent\python.exe collectors\odds_api.py --lines --dry-run
C:\Users\cwech\anaconda3\envs\nfl_agent\python.exe collectors\odds_api.py --props --dry-run
# Positional attrition: freeze the Week-1 slot baseline (once; commit data/attrition/), then inspect
C:\Users\cwech\anaconda3\envs\nfl_agent\python.exe scripts\build_attrition_baseline.py
C:\Users\cwech\anaconda3\envs\nfl_agent\python.exe -m processing.attrition --team CAR
# Season context (phase, week, working sheet)
C:\Users\cwech\anaconda3\envs\nfl_agent\python.exe -m processing.season
```

## Environment

- **Conda env:** `nfl_agent` at `C:\Users\cwech\anaconda3\envs\nfl_agent\python.exe`
- **Do NOT use `conda activate`** in scripts — call the Python exe directly
- **Key packages:** openai, streamlit, feedparser, beautifulsoup4, gspread, google-auth, sentence-transformers, yt-dlp, openai-whisper
- **Secrets:** `.env` (API keys), `secrets/` (cookies), Google service account key at `C:\Users\cwech\Documents\Football\Keys\fp-data-357113-a6174bb87054.json`

## Architecture

7-step daily pipeline (build-report runs late so depth-chart and projection diffs flow into the report):
1. **Collect** — RSS (ESPN, PFT, CBS, Athletic, plus 32 SB Nation team blogs), web (NFL.com transactions/injuries, Athletic team pages, 32 SI.com team pages), Reddit (r/nfl), beat writers, plus — on the cloud run only — X/Twitter insider lists via TwitterAPI.io — all parallel. **No YouTube** — transcripts are produced by `scripts/collect_youtube.py` running locally and consumed only by the YouTube Report dashboard tab and (optionally) the local daily report's YT section. Then `processing.quality_filter` strips obvious fluff (voting articles, off-cycle mock drafts, jersey reveals, trivia) before dedup, and `reclassify_injury_items` retags title-obvious injury-status news to `category="injury"` so the Injuries section works outside game weeks (NFL.com's injury page is empty all offseason).
2. **Deduplicate** — Embedding-based (sentence-transformers) with transaction-aware name matching and a same-team guard (team-tagged non-transaction items with disjoint team sets never merge — keeps the 32 per-team ESPN camp-intel articles from collapsing into one group). Cross-day filter (2-day lookback, 0.82 cosine) suppresses repeats from previous days; `cross_day_dedup.skip_title_patterns` exempts rolling daily-republished articles (ESPN "training camp: Latest intel").
3. **Summarize** — OpenAI gpt-5.4-mini, single call per section. Article bodies (3.5k–8k chars each) flow into the team-notes prompt so depth-chart and post-draft pieces yield real player-level bullets, not just title-level paraphrase.
4. **Snapshot projections** — Google Sheets: player metrics (80 cols), fantasy points (PPR/rank), team metrics (66 cols). Compares against most-recent snapshot strictly *before today's date* (otherwise same-day re-runs would diff today against itself).
5. **Scrape depth charts** — OurLads, all 32 teams, all positions; tracks promotions / demotions / adds / removes / team changes / position changes. Same prior-day comparison logic as projections.
6. **Build report** — JSON + HTML with: Transactions (position-tagged), Injuries, Depth Chart Movement, Today's Projection Movers, Team Notes (per-team bulleted with `[N]` citations), League-Wide Notes (cross-team items only). When invoked with `--include-yt-section` (local only), `processing.yt_section.build_yt_section` reads `data/raw/<date>/youtube.json` and appends a YouTube subsection (press-conf summary + per-team transcript bullets).
7. **Cleanup** — Old data pruning per `storage.{reports_to_keep, raw_data_to_keep}` in settings.yaml.

## In-season mode (season.phase switch)

`config/settings.yaml → season.phase` is the switch: `offseason` runs the pipeline exactly as
described above (preseason sheet snapshot, six sections); `in_season` adds the pieces below.
**Nothing offseason is removed** — flip back to `offseason` next spring. All in-season code is
additive and gated on `processing.season.is_in_season()`; `tests/test_offseason_parity.py` pins
the offseason path.

- **Week + working sheet:** `processing/season.py` reads each weekly sheet's `Working_Game_Proj!C2`
  (Current Week). The **secondary** sheet (`projections.in_season.sheets.secondary`) is the working
  copy **only on Tuesday** (`season.secondary_weekdays`) while MNF finishes; the active sheet is the
  one showing the higher week, tie → main/primary. Schedule (games, byes, opponents, IR return
  math) is cached from the primary sheet's `Schedule` tab into `data/schedule/<year>.json`.
- **Weekly snapshots (Step 4 in-season):** `processing/weekly_projections.py` parses
  `Working_Player_Proj` (32 team blocks, each with its own header row where `G=="ID"`; Status
  col Active/PS/IR; the `#` col is a global row number, so a per-team `depth` is derived), `Working_Game_Proj`, `Player_Projections` (PPR + POS Rank) and
  `Working_Kicker_Proj` into `data/weekly_projections/<season>/wk<NN>/<sheet>/<date>/` +
  `active.json` pointer and its own `changelog.csv`. Separate tree on purpose: `data/projections/`
  and the Projections page stay preseason-only. Reuses `_build_player_col_map` (now takes
  `col_start`/`col_end`; defaults unchanged) and `diff_snapshots`/`diff_fantasy`.
- **Roster events + state (Step 5b):** `collectors/nflverse_roster_collector.py` (GSIS-keyed daily
  baseline, `data/roster/nflverse/<date>.json`) + `processing/roster_events.py` merge four sources
  into `data/roster/events.jsonl` and `data/roster/state.json` — NFL.com transactions (now carry
  structured fields in `NewsItem.extra`; official), nflverse status flips, OurLads reserve-bucket
  crossings (`depth_chart_collector.split_reserve_changes` — IR/PUP/NFI/SUS/DFR/PS-IR are status
  in-season, not positions, so within-IR "promotions" are dropped; IR -> DFR is
  `ir_designated_return`, not an activation — until 2026-10-16 it was logged as one, healed on
  load by `roster_events.heal_event`), and insider tweets/news via a
  precision-first regex classifier (`confidence: reported` until confirmed). State tracks
  IR date → `earliest_return_week` (4 games, byes skipped) and practice-squad `elevations_used`
  (max 3). NFL.com's feed has no elevation / IR-activation rows — those come from nflverse flips
  and news. **nflverse lags NFL.com by days, not hours** (a Sept 7 termination was still ACT on
  Sept 9; injury-settlement releases stayed IR for 4–6 days): an official event older than the
  baseline still applies within `roster.official_override_days` (7) when the baseline still shows
  the pre-move state on the same team (`_baseline_predates`); older than that it is history only.
- **Practice-squad elevations (Step 5f):** `collectors/espn_transactions_collector.py` — standard
  elevations are due **4:00 PM ET the day before a game** (Sat for Sunday, Wed for Thursday, Sun for
  Monday) and an elevated player is active for that game, so they have to be known the same night.
  NFL.com publishes them in **none** of its six transaction categories; nflverse shows the flip a day
  late and can't tell an elevation from a promotion until the player reverts. ESPN's
  `site.api.espn.com/.../nfl/transactions` names them in words the same afternoon ("Elevated LB Bralen
  Trice and TE Nick Muse from the practice squad"), so it is the primary detector, at
  `confidence: confirmed` — which is what advances `elevations_used` and makes the 3-per-season cap
  enforceable. Parsing: the clause is matched with a regex, never by splitting sentences (names carry
  periods — "C.J. Donaldson", "Velus Jones Jr."); positions are sometimes doubled ("LB LB"); a
  description bundles unrelated moves and only the elevation clause is read. ESPN dates rows by day
  (all stamp 07:00Z) and sometimes by *game* day, so rows are filtered by
  `roster.elevations.lookback_days`, never by "is this today", and the ledger's near-duplicate rule
  absorbs the repeats. Second detector: nflverse `status == ACT` while `status_description_abbr` is
  still a P-code is an elevation, not a promotion — `build_state` reads that fingerprint off the
  baseline too, so an elevated player stays `PS` instead of looking signed to the 53.
  `reconcile_promotions` relabels an older guessed `ps_promoted` once a confirmed elevation for the
  same player lands. The same feed also carries **practice-squad promotions** ("Signed WR Jamaal
  Pritchett from the practice squad", "... from Atlanta's practice squad to the active roster"):
  `collect_ps_moves` returns both kinds tagged with `event_type`, promotions become confirmed
  `ps_promoted` events (`source_kind: espn`, which like `official` may override a lagging nflverse
  baseline for `official_override_days`), and `missing_active` accepts a player nflverse still
  calls DEV when roster state has him ACT from an official/ESPN source — never from news alone.
  A bare "Signed X to the active roster" is ignored (as often a street free agent).
  **ESPN is slow and uneven, so CBS backs it up:** at 7:40 PM ET on 2026-10-03 ESPN had Saturday
  elevations for 10 clubs, CBS's transaction log (`collectors/cbs_transactions_collector.py`,
  `roster.elevations.cbs`) ~30, and GitHub's runners were even served a copy of ESPN's feed ending
  the day before — `fetch_transactions` now cache-busts, refetches (3×) when the newest row predates
  today ET, and logs `newest row <date>`. CBS only says `Active/prac. squad` (either direction,
  elevation or promotion — it used it for a signing *to* the PS), so a CBS row becomes an elevation
  only when roster state has the player on that club's PS (a nickname resolves to the one PS player
  with that last name + initial: CBS "Cameron" = nflverse "Cam") **and ESPN mentions him in none of
  the club's rows**. Those land `confidence: reported`, `source_kind: cbs` — on the dashboard at
  once, but `elevations_used` advances only when ESPN's own row confirms them via `confirm_reported`. `elevated_not_projected` is scoped to `projections.in_season.positions`: a normal
  Saturday elevates ~45 players league-wide and most are DB/LB/OL who were never going to have a row.
- **Injury report tracker (Step 5c):** `collectors/injury_report_collector.py` — team sites
  (`https://www.<site_domain>/team/injury-report/`, `site_domain` per team in `config/teams.yaml`;
  official, full Wed/Thu/Fri grid + game status, both clubs per page) → RotoWire league-wide JSON
  (`/football/tables/practice-report.php`) → NFL.com `/injuries/` fallback. Accumulates the week
  in `data/injuries/<season>/wk<NN>.json`, diffs day-over-day into the "Injury Report Changes"
  section (new listing, practice up/downgrade, designation, cleared). The offseason blob
  `scrape_injuries` in `web_scraper.py` is untouched. Week-boundary rules (Week 2 was polluted
  by Week 1 until these existed): **NFL.com keeps the finished week's page through Tuesday**, so
  its rows are dropped whenever the page's week ≠ the week being collected; every practice code
  is held to the team's three report days (`team.practice_days` — the club page's own headers,
  else `practice_report_days`: Sun → Wed/Thu/Fri, Mon → Thu/Fri/Sat, Wed/Thu/Fri games → the
  three days before), and NFL.com's undated "latest" status goes to the most recent report day;
  a designation counts only if reported on/after the final report day (`game_status_date`);
  **RotoWire's `status` is its own fantasy tag, never a designation**; a bye team's page (last
  week's matchup) is skipped. `merge_into_week` re-applies all of this to the file on every run
  (`_sanitize_team`), so an old file repairs itself. Cleared players stay in the file for the
  change feed but are hidden on the dashboard and ignored by the audit.
- **Game-day inactives (Step 5e):** `collectors/inactives_collector.py` polls ESPN's per-game
  competitor roster (`sports.core.api.espn.com/.../events/<id>/competitions/<id>/competitors/<cid>/roster`)
  for games within 2.5h of kickoff or finished within 30h: `active: false` before kickoff
  (accepted only when 40–53 players are dressed, i.e. the list is really posted), `didNotPlay`
  after. ESPN's JSON APIs 403 browser User-Agents — the collector keeps requests' default UA.
  Identity via ESPN `playerId` → nflverse `espn_id`; unknown players fall back to the athlete
  record (cached in `data/inactives/espn_athletes.json`). Week file
  `data/inactives/<season>/wk<NN>.json`; report section **Game-Day Inactives** (skill positions
  bolded); audit alert `inactive_but_projected`; dashboard **Inactives** page.
  `.github/workflows/inactives.yml` runs `scripts/run_afternoon.py --inactives-only` right after
  each inactives window (Thu/Sun/Mon evenings, Sun midday/afternoon, plus Wed/Fri/Sat crons that
  no-op without games).
- **Market lines (Step 2c):** `collectors/odds_collector.py` — a **read-only** view of the
  `NFL Odds` project (`Projects/NFL Odds`), which pulls The Odds API and prices it against these
  same weekly sheets. The collector itself calls no betting API (the same fp-data service account
  reads both books); the direct pulls live in `collectors/odds_api.py` (below). Three gspread reads — `SB_GameLines` on the odds sheet
  (consensus spread/total/ML, Pinnacle as the sharp reference, plus the already-computed
  `FP Flag` = market vs the projection sheet's own line), the "NFL Market History" workbook's
  `<season>_W<ww>` tab (per-pull player x stat rows: `ours`, `mkt_mu`, `cons_line`, `flag`), and
  `Pull_Status` row 3 for freshness + which week was priced. Accumulates
  `data/odds/<season>/wkNN.json` and diffs day-over-day into the **Line Movement** section.
  Runs at **2c**, before summarization, so the Team Notes prompt can carry the week's line;
  everything downstream reads the file, never the sheet.
  **Direct Odds API pulls (`collectors/odds_api.py`, since 2026-10):** (1) **game lines** — one
  `/odds` call, `h2h,spreads,totals` x `us,us2,eu` = **9 credits** for the week, built into exactly
  `read_game_lines`' dict shape (median consensus, best line strings, Pinnacle de-vigged
  `home_p`, the sheet's own Spread/O-U from the active weekly snapshot → `FP-SPREAD/TOTAL/BOTH`)
  and folded in through `merge_into_week`. Runs automatically first thing in `run_odds_step` for
  `run in odds.api.game_lines.auto_runs` (am / pm / injuries / gameday; skipped when the last API
  lines pull is under `auto_min_gap_minutes`, 60) and from the **Pull game lines** button.
  (2) **player props** are NOT priced here: `pull_props` dispatches the NFL Odds project's own
  `pull-sportsbook.yml` (`mode` refresh ≈ 550 credits, or anytime_td ≈ 40), polls it to completion
  (≤ 15 min; that workflow's `concurrency: pull-sportsbook` queues it behind a scheduled pull),
  and the ordinary sheet read then picks the new pull up. Budget (`odds.api.props`, pure
  `props_budget`, enforced server-side from the committed ledger `data/odds/api_usage.json`):
  ≥ 6 h since ours *or* the project's last pull, ≤ 2/day (ET), ≤ 4 per NFL week, and ≥ 7,000
  credits left after a ~600-credit pull; a failed run that still spent ≥ 100 credits counts.
  **The week file's `pull` block has two halves:** `pulled_at` / `stale_reason` = the project's
  pull (props + its game lines); `games_at` / `games_source` (`sheet`|`api`) / `games_age_hours`
  / `games_stale_reason` = whoever last wrote the games. A sheet read never overwrites API lines
  newer than the project's pull (`collect_odds` freshness guard: `games=[]`, stored games and
  their sheet-drift flags survive, props still merge), and a stale props read preserves them.
  Consumers gate on the right half: Team Notes' game line and the audit's `sheet_line_stale` on
  `games_stale_reason`; `market_proj_gap` / `market_only_player` on `stale_reason`; old files
  without the split fall back to `stale_reason`. `pull_log` entries carry `source` (+ credits).
  Three source facts drive the design:
  a `--merge` (anytime-TD-only) pull means "the previous pull" is resolved **per (gsis_id, stat)**;
  game lines have **no** history upstream (`market_history` is player x stat only) so the per-game
  series is kept here, deduped on content because a re-price reuses the odds' timestamp; and
  `MKT-ONLY` / `FP Flag` are *state*, not movement, so each fires once and then only on change.
  Stale pulls (wrong week, or older than `odds.max_pull_age_hours`) label themselves and suppress
  the audit's market alerts rather than flooding it. **Movement belongs to the pull that produced
  it:** most runs see no new pull, so a run with none keeps the last pull's `changes`, and every
  new pull is appended to `pull_log` with its `seen_at`. The report section is built with
  `window=True, since=report_window_start(date)` — every pull first seen after the *previous day's*
  report — so Thursday 4 PM's moves reach Friday morning's report, and the afternoon rebuild covers
  the same window (it can only add, never blank the morning's section). The dashboard page leads
  with **Movement** (`processing/line_insights.py`), measured from a page-level **Moved since**
  baseline — Open / Yesterday's report / Latest pull. Every non-open baseline is a cutoff on when
  this repo first *read* a pull (`pull_log[].seen_at`; a pull's read time is the first `seen_at`
  at or after it), and "Latest pull" covers every pull the latest read brought in (a full prop
  pull and an anytime-TD merge pull often land in one read). Movement is kept apart from state:
  `team_movement` (every team's implied total then → now, a diverging bar chart, the move split
  exactly into `from_total` = Δtotal/2 and `from_spread` = −Δspread/2), `sheet_vs_market` (the
  sheet's implied total vs the market's now — a state, no baseline), and `player_movement` (one
  row per player grouping the stats that moved at least N× their threshold; a RED/AMBER flag on a
  line that did not move adds no row — flags live on Market vs projections). Props carry
  `history: [[pulled_at, mkt_mu], ...]` (value changes only, rebuilt from the whole week tab on
  every read), which is what makes a mid-week baseline possible; older files fall back to
  `opened`/`previous`. Teams whose game is over are left out. **Recent pulls** lists
  `pull_log`, falling back to a state-derived latest-pull diff for files without one.
- **Projection audit (Step 5d):** `processing/projection_audit.py` cross-checks the active sheet
  against roster state / nflverse / injuries / inactives / OurLads / schedule: `status_conflict`
  (projected but on IR/PS), `sheet_status_stale`, `wrong_team`, `missing_active` (QB only when
  the starter is missing; FB/returners/KO skipped; a team block with < 8 rows collapses to one
  `team_block_incomplete` warning), `out_but_projected`, `inactive_but_projected`,
  `elevated_not_projected`, `elevation_limit`, `opp_mismatch`, `bye_projected`,
  `ir_return_window`, `unconfirmed_report`, `stale_secondary`, plus the market checks
  `sheet_line_stale` (the sheet's Spread/O-U drifted from the market — it drives every
  player projection in that game), `market_proj_gap` (RED only; correlated stats collapse
  to one alert per player) and `market_only_player` (quoted by the market with **no row**
  on the sheet — a projected zero is not the same thing).
  **`missing_active` answers "are the right guys projected" from nflverse, never from OurLads.**
  Until 2026-09-22 it drew candidates from nflverse and then let the depth chart's *position label*
  overrule nflverse's, so Tyler Goodson (DAL, nflverse `ACT`/`RB`, promoted off the PS 09-16) was
  dropped as a `KR` and Blake Grupe (NYJ, `ACT`/`K`) as a `KO` — the 09-20 audit carried zero
  `missing_active` alerts while both sat on an active roster with no row, and had for four days.
  The chart is now enrichment only: it may demote a `depth >= 4` player to info and may raise a QB
  it calls the starter, but it can never suppress a candidate. Fullbacks and returners come from
  nflverse's own `depth_chart_position` (the only active skill players whose `depth_chart_position`
  differs from `pos` are the ~13 RB-listed fullbacks — a clean separator). QBs otherwise fire only
  when a club projects **no** active QB, which is what keeps the 51 league-wide backups quiet. Past
  `projection_audit.ourlads_max_age_days` (3) the chart's ranking is ignored and `depth_chart_stale`
  says so, rather than letting every dependent check degrade in silence.
  A practice-squad player marked ACTIVE
  with an elevation dated inside the week's Tue..Mon window (`elevated_this_week`) raises neither
  `status_conflict` nor `sheet_status_stale`: the sheet is right for that game and he reverts on
  his own. Output `data/audit/<date>-<run>.json`;
  week-scoped dismissal keys in `data/projections/audit_dismissals.json` (cloud: "Save dismissals
  to repo" via `_repo_sync.push_audit_dismissals_to_repo`).
- **Team Notes in-season prompt:** `summarizer._team_note_prompt_multi/_single` return the
  historical prompt text byte-for-byte when `game_line` is None (offseason;
  `tests/test_team_notes_prompt.py` pins it). In-season, `_in_season_game_lines()` injects
  "Week N: BUF visits HOU on Sunday …" (or "on bye") and the bullets are ranked by impact on THIS
  week's projections: usage/role changes → injury-driven opportunity → game plan & matchup →
  elevations/returns → everything else; schedule restatements and general betting talk are
  excluded. When the odds week file is fresh, the game line is appended to that context
  ("— LAR -3.5, total 48 (down 1 from 49)") and the prompt permits a *significant move* as
  evidence for a game-script or role claim — never a restatement of the number itself.
  `_append_opponent_injuries` then appends the **opponent's** designations from
  `data/injuries/<season>/wkNN.json` ("— NYG injury report: Adebo (CB, knee) did not practice,
  Banks (CB, calf) questionable"). This is the only route by which a cross-team read reaches Team
  Notes: each team's item pool is built from items tagged with THAT team, so a depleted opposing
  secondary is otherwise invisible no matter how the pool is ranked. A player with no designation
  counts when he sat out the week's last practice (that is how an IR-bound player reads on the
  club page) unless the injury is `NIR - Rest`; bye teams are skipped; a missing week file leaves
  every line untouched, which is why `tests/test_team_notes_prompt.py` stubs both appenders.
- **Positional attrition ("who is each team down, by slot"):** `processing/attrition.py`. The
  injury sections list players; this says a club is down its **CB1 + CB2** or **WR1 + WR3**, and
  keeps remembering a starter IR'd in Week 2 (OurLads moves him to its `IR` bucket and promotes the
  backup, so the live chart hides the loss). Slots are **frozen once from the chart just before
  Week 1** by `scripts/build_attrition_baseline.py` → `data/attrition/<season>/baseline.json`
  (committed; dates under `settings.yaml → attrition`): QB/RB/WR/TE ranks from the Week-1 sheet
  (`WR1..3` starters), OL (named spots) / IDL / EDGE / LB / CB (NB = CB3, a starter) / S from
  OurLads ranked by depth then row. Three OurLads facts drive the builder: the page ends with a
  **practice-squad block** reusing plain labels (WR, C, DT, LB, CB, S, ED…), so a player counts only
  when nflverse has him `ACT` on the baseline date (an unmatched name is kept on any row that block
  never uses); **DE rows sit inside** when the team also lists LOLB/ROLB/RUSH/ED (odd front); and
  the snapshot kept one row per name, so a starter who returns kicks was stored as `KR1` — a
  returner whose nflverse position fits fills the empty LCB/RCB or SS/FS row (logged in `repairs`;
  `baseline_overrides.json` `{team: {label: name}}` for the rest). Since 2026-10 the collector keeps
  displaced rows in `also: [{pos, depth}]` (pos/depth unchanged, last row still wins), which the
  builder reads first. Status per baseline player, most severe wins: roster state IR/PUP/NFI/SUS
  (`since_week` from `ir_date`) and this week's inactives / OUT = 1.0, D 0.75, a non-rest
  last-practice DNP 0.5, Q 0.35; traded/released/practice-squad = **departed** (greyed, never
  scored). Unit score = Σ status × slot weight (starter 1, first backup ½, deeper ¼) →
  none/mild/notable/severe (1.75 ≈ two starters out; QB1 alone is severe). Players lost before
  Week 1 are not counted. Surfaces: the **Depth Attrition** page (32 × unit heat map, click a row
  for the detail with next man up, opponent side by side), an **Attrition by position** panel on
  the Team page (team + opponent), and `summarizer._append_attrition`, which appends "— BUF down:
  WR1 Moore (IR wk2)" and "— NYG depleted: CB1 Banks (IR wk2), CB2 Adebo (out)" to the Team Notes
  game context (stubbed in `tests/test_team_notes_prompt.py` like the other appenders). Nothing is
  written per run — every surface recomputes from the baseline + the existing week files.
- **Team Notes own the role angle of a status change:** the in-season prompt used to say "mention
  a transaction/injury ONLY to add the role/usage angle", which the model read as permission to
  stay silent — on 2026-09-19 Puka Nacua's hip DNP sat at `LAR.sources[0]` and drew zero bullets
  while three of five LAR bullets went to defense. It now forbids restating the **status line**
  but *requires* the bullet whenever a change has a role consequence, allows the bullet to be
  keyed to the **beneficiary** rather than the injured player, and caps non-skill (OL/defense/ST)
  bullets at one. Statuses themselves still belong to the injury sections.
- **Team pool ranking (`_diversify_by_source._score`):** `(team_specific, primary_title, deep,
  fantasy_signal, body_len, published)`. Body length alone used to decide, which buried a 745-char
  "WR1 misses practice" report under season columns. `_FANTASY_SIGNAL` (usage/opportunity language
  — "did not practice", "misses practice", route/target share, committee, in line for) now
  outranks length; length falls back to `summary`, then to the title, because The Athletic arrives
  paywalled with the dek in the title and no body. `team_specific` demotes league-wide roundups
  (`>= 4` tagged teams — "NFL Week 2 uniforms" was tagged with all 32 and burned a slot in all 32
  pools); a real matchup preview tags 2, and roundups are demoted rather than dropped so a thin
  pool still has a fallback.
- **Report + dashboard:** six phase-gated sections (`roster_moves`, `practice_squad_elevations`
  — week-scoped, so Saturday's batch is still on Sunday morning's report — `injury_report_changes`,
  `game_day_inactives`, `line_movement`, `projection_audit`), `DailyReport.season_meta` / `inactives` / `odds` /
  `pm_updated_at`, and the in-season dashboard pages (Home week hub / Roster State / Injury
  Report / Inactives / Projection Audit / Line Movement — shared loaders in `dashboard/in_season_data.py`).
- **On-demand refresh (cloud):** `run_afternoon.py --only <targets>` where targets are any of
  `roster, elevations, injuries, inactives, transactions, odds, odds_lines, odds_props` (or `all`
  — every target **except the paid `odds_lines` / `odds_props`** (`PAID_TARGETS`): a "Refresh
  everything" click must never spend credits). `odds_props` runs `pull_props`, `odds_lines`
  `pull_game_lines`, both before the same `run_odds_step(run="refresh")` sheet read. Mapped onto
  `run_in_season_steps`' `skip` set by `plan_for_targets`. `odds` re-reads the NFL Odds project's
  sheets via `run_odds_step` (no Odds API call, 0 credits — a new *price* still needs that
  project's own pull) and skips every in-season step; the audit it always re-runs is what turns
  new lines into market alerts. Two implications are deliberate:
  **transactions implies roster** (the NFL.com scrape only writes `web_pm.json`; those rows become
  roster events solely by being handed to `run_in_season_steps` as `news_items`) and **inactives
  implies elevations** (the game-day poll exists partly to beat the Saturday 4 PM ET deadline),
  which makes `--only injuries` / `--only inactives` produce skip sets identical to the older
  `--injuries-only` / `--inactives-only`. Those two branches are **not** refactored — six crons,
  three `.bat` dispatchers and `tests/test_run_afternoon.py` pin them — and a test asserts the
  literals still match. The audit is never skipped, `create_missing` is always False (a refresh
  updates a report, never authors one) and `_refresh_active_sheet` is unreachable, so a refresh
  cannot move the active-week pointer as a side effect. Dispatched from the dashboard's Refresh
  buttons via `.github/workflows/refresh.yml` (`dashboard/_workflow_dispatch.py` +
  `dashboard/refresh_controls.py`); see **Scheduling**.
- **Afternoon run:** `scripts/run_afternoon.py` (cloud cron `.github/workflows/in_season_pm.yml`,
  21:34 UTC, shares the `daily-pipeline` concurrency group; skips itself in the offseason) —
  transactions + nflverse + OurLads + injuries + audit, then updates `data/reports/<date>.json`
  **in place** (no LLM). `run_in_season_steps` in `run_daily.py` is shared by both runs.

## YouTube — separate tool

YouTube collection is decoupled from the news pipeline because yt-dlp doesn't work on GitHub Actions CI. The split:

- **`scripts/collect_youtube.py`** runs locally; calls `collect_youtube` for the chosen date, writes `data/raw/<date>/youtube.json`, `data/transcripts/<date>/*.txt`, and updates `data/youtube_seen.json`.
- **Local daily report** (`run_daily.py --include-yt-section`) reuses the saved file via `_load_existing_transcripts` and calls `processing.yt_section.build_yt_section` to attach press-conf + per-team subsections to that day's report.
- **Cloud daily report** (GHA cron, no flag) ignores transcripts entirely. Transactions / Injuries / Depth Chart / Projections / Team Notes / League-Wide only.
- **Cloud `YouTube Report` dashboard tab** (`dashboard/views/yt_report.py`) takes a date range, reads matching `youtube.json` files in repo, and calls the same `build_yt_section` on demand. The user pushes transcripts; visitors trigger summarization with one click each. Per-team bullets linkify their `[N]` citations to the source video and the press-conference block lists its source videos (`build_citation_linker` in `dashboard/citations.py`, shared with the Daily Report). Two cache layers: `@st.cache_data` (in-memory) over a durable disk cache (`processing/yt_cache.py` → `data/yt_reports/<key>.json`, keyed by date-range + selected video IDs) so a previously generated range reloads instantly and spends no tokens even after a Streamlit redeploy. Cache files are gitignored and never committed.

## Podcasts — separate tool

Podcast collection mirrors the YouTube tool but reads RSS instead of YouTube, and needs **no Whisper/yt-dlp** (so it's CI-safe). Strategy: **transcript-tag first, show-notes fallback** — use a show's Podcasting 2.0 `<podcast:transcript>` (VTT/SRT/JSON, parsed by the same `_transcription.parse_subtitle_file`) when present, else the episode's show notes. In practice the big network feeds (Megaphone/Acast/Art19) rarely publish the tag, so most episodes summarize from show notes; flip a per-feed `transcribe: true` flag later to Whisper the audio if notes prove too thin.

- **Feeds:** `config/sources.yaml` under `podcasts:` — `{name, team (abbr or "NFL"), feed_url, itunes_id}`. Resolved from the iTunes Search API via `scripts/resolve_podcast_feeds.py` (re-run after editing the curated name→team list inside it). Loaded by `config_loader.get_podcast_feeds()`.
- **`scripts/collect_podcasts.py`** runs locally (or CI); `collect_podcasts` fetches all feeds in parallel, writes `data/raw/<date>/podcast.json` + `data/transcripts/<date>/pod_*.txt`, and dedups by episode GUID via `data/podcast_seen.json`. Episodes are stored as `models.Transcript` (GUID in `video_id`, show title in `channel_name`, `method` = `transcript`|`shownotes`).
- **`Podcast Report` dashboard tab** (`dashboard/views/podcast_report.py`) mirrors the YouTube tab: date range → checkbox episode table (sort/filter in pandas to dodge the data_editor sort bug; all episodes checked by default) → on-demand `build_yt_section` (reused — episodes are Transcript lists) rendered as **Episode Highlights** + **Per-Team Notes** with `[N]` citations. Disk cache `processing/podcast_cache.py` → `data/podcast_reports/<key>.json` (gitignored).

## Twitter — cloud-collected source + on-demand report

X/Twitter insider lists are read via the **TwitterAPI.io** REST API (a cheap third-party scraper, ~$0.15/1k tweets — API-key only, CI-safe, unlike yt-dlp). Lists in `config/sources.yaml` under `twitter_lists:` (`{name, list_id, optional team}`); knobs in `config/settings.yaml` under `twitter:`; key in `.env` / GitHub secret `TWITTERAPI_IO_KEY`.

- **Collection is cloud-only.** `run_daily.py` collects tweets ONLY when `GITHUB_ACTIONS` is set (`collect_twitter_on_ci`), so the local scheduled task and the cloud run don't both pull and bill. `collectors/twitter_collector.py` maps each tweet to a `NewsItem` (`source_type="twitter"`, dedup via `data/twitter_seen.json`); they flow through quality-filter → dedup → Team Notes / League-Wide like RSS. Standalone `scripts/collect_twitter.py` + `.github/workflows/twitter.yml` (`workflow_dispatch`-only) are for manual backfill.
- **Fluff scrub:** Twitter-scoped promo/holiday regexes in `content_filter.drop_patterns_by_source_type.twitter` (`quality_filter`); an un-teamed tweet only reaches League-Wide if it carries a news signal or names a known player (`summarizer._league_wide_eligible` / `_TWITTER_LEAGUE_SIGNAL`).
- **`Twitter Report` dashboard tab** (`dashboard/views/twitter_report.py` + `processing/twitter_section.py`): on-demand LLM report that (1) LLM-attributes each tweet to a team even with no team named (correcting keyword false positives), (2) clusters same-story tweets into one bullet with multi-`[N]` citations to the tweet **account** (`summarizer._citation_source`), and (3) offers a pop-open raw tweet list. Disk cache `processing/twitter_cache.py` → `data/twitter_reports/<key>.json` (gitignored).

## Google Sheets

- **Spreadsheet ID:** `1bQtJKplmdOAEmKA1zCdSe8TeVFdOqO3fd-vUgtP1dH0`
- **Service account:** `fp-data@fp-data-357113.iam.gserviceaccount.com`
- **Sheets tracked:** `PreSeas_Working_Plyr_Proj` (player metrics), `Preseason_Projections` (fantasy points/rank), `Working_Tm_Proj` (team metrics)
- **Team abbrev mapping:** ARI↔ARZ, BAL↔BLT, CLE↔CLV, HOU↔HST, LAR↔LA
- **Adj columns** = user's manual adjustments. The column preceding each Adj is the projection for that stat.
- **Duplicate header:** "YPA Adj" appears twice (Scramble and Pass) — code disambiguates as "Scramble YPA Adj" / "Pass YPA Adj"

## Key Design Decisions

- **Odds: props are read, game lines may be pulled:** the `NFL Odds` project's key is the
  **20,000-credit/month** plan (~16,800 budgeted for its seven weekly pulls). The sheet read
  stays the source of props and all pricing (Market_Check flags, history). On top of it the news
  agent pulls **game lines directly** (9 credits — cheap enough to run in every scheduled run)
  and can **dispatch the project's own props pull** (~550 credits) under a ledger budget, so a
  Wednesday report is not silenced by a 38-hour-old Tuesday pull. Every call is logged in
  `data/odds/api_usage.json`; every surface labels which half (lines / props) is how old, and a
  stale half only suppresses the checks that depend on it.
- **Reuse the market verdicts, don't re-derive them:** `FP Flag` (market vs the sheet's
  spread/total) and `flag` (AMBER/RED/MKT-ONLY/THIN, market vs our projection) are already
  computed upstream against calibrated per-stat bands. Only *movement* thresholds — how big
  a move earns a bullet — are new config (`odds.thresholds`).
- **Quality pre-filter:** `processing/quality_filter.py` drops items whose titles match configurable regexes (voting/trivia/uniform-reveal/off-cycle-mock-draft) before dedup. Tuning lives in `config/settings.yaml` under `content_filter:`. Keeps fluff out of every downstream stage including LLM cost.
- **Transaction dedup:** Requires first+last name match. Team names + transaction verbs stripped to prevent false merges of structurally similar titles.
- **Dedup group representative:** `pick_primary` in `processing/deduplicator.py` ranks original-reporting outlets (ESPN, Pro Football Talk, CBS Sports, NFL.com, The Athletic, named beat writers, etc.) above aggregator/blog coverage (SBN team blogs, SI team pages, Reddit). When SBN is just commenting on an ESPN scoop, the cited representative is ESPN even if SBN's body is longer. Within a tier, longest summary wins, then earliest published.
- **Transaction position tagging:** `summarize_transactions` pre-tags lines as `[TEAM / POS]` so the LLM produces bullets like "Lions signed LB Joe Bachie". Position (`_transaction_position`) = the feed's own field (NFL.com's is blank) → the latest depth chart (specific: CB, DT; matched on normalized name) → the newest nflverse roster snapshot (group: DB, DL, OL — needed because most signings are street free agents on no club's chart; a duplicate name resolves on the transaction's team or not at all). Side-tagged positions (LDT, MLB, etc.) are normalized to generic ones (DT, LB).
- **Press conference count:** Reports count of summarized (not collected) transcripts. Low-signal content filtered by keyword scoring.
- **Team Notes (renamed from Team Highlights):** One bullet per development, bold named subject, ends with `[N]` citation. Single-source teams still pass through an LLM "SKIP" quality gate. Multi-source teams get bulleted output, not a paragraph synthesis. Transactions and injuries are filtered out of per-team pools (covered by their own sections). Bullets are **ordered by fantasy impact**; qualitative role signals ("running with the first team", "in the mix for WR3") are kept (numbers are a bonus, not required), only contentless praise is dropped.
- **Player-news extractor is tunable + model-upgradeable:** the Team Notes news call is the highest-value extraction step. Its model / reasoning_effort / max_output_tokens are configurable in `settings.yaml` under `openai.sections.team_news` (ships at `gpt-5.4-mini` @ `reasoning_effort: medium`; set `model: "gpt-5.4"` to upgrade ONLY this section). `_call_model`/`_call_openai` accept an OpenAI-only per-call `model` override; `_record_openai_usage` prices off the call's actual model and labels the run `pricing_model: "mixed"` when sections differ, so cost stays correct and the report footer shows "(mixed models)".
- **ESPN bodies via content API:** `www.espn.com` HTML is bot-walled from GitHub Actions datacenter IPs (page scraping always returned 0 chars on CI). `collect_espn_team_news` fetches `type=="Story"` bodies from `content.core.api.espn.com/v1/sports/news/{id}` instead (not walled), tag-stripped, with page scrape as fallback and `Media` (video) skipped. Log line "ESPN bodies: N via content API, ..." makes failures visible.
- **Article body fetching:** Athletic, SI, ESPN (national + team API), CBS Sports articles get their `<p>` body extracted at scrape time and stored in `NewsItem.full_text`. SBN feeds expose `content:encoded`, parsed in the RSS collector. Team-notes prompt uses a 5000-char window for "deep" articles (depth charts, post-draft recaps, every-pick breakdowns) and 1200 for ordinary news, so the LLM can reach beyond QB notes into RB/WR/TE/OL coverage.
- **Source diversity in team pools:** Per-team selection runs a relevance score (deep article > ordinary, then body length, then recency) with a soft cap of `limit // 2` items per source. SI items pseudo-stamped at scrape time can't crowd out SBN/Athletic items with real timestamps, but a single source can still take up to half the pool when warranted.
- **Team-notes prompt rules:** Surface non-obvious takeaways (skip "the franchise QB is still the starter"); prioritize offensive skill players (QB/RB/FB/WR/TE) over OL over defense / special teams; never invent a player's first name — if the source only gives a last name, the bullet uses only the last name.
- **League-Wide Notes:** Items with empty `teams` list and `category not in {transaction, injury}`. Candidates ordered non-Twitter-outlets-first (then primary source, then recency — pure recency let the tweet firehose crowd real outlets out of the 25-item window); untagged tweets matching `league_wide.twitter_exclude_patterns` (other-sport chatter) are ineligible. Capped at 8 bullets, inline `[N]` citations, sources never cited inline are trimmed from the rendered list.
- **Team Notes pool size is configurable:** `team_notes.item_limit` in settings.yaml (ships at 12; code default 8) sets how many items per team reach the Team Notes LLM call — during camp a busy team can have 90+ candidates. `team_notes.source_limit` (10) sizes the report's flat per-team source list to match.
- **Projection rank changes:** Only shown for players whose Adj columns actually changed — prevents noise from cascading rank shifts. Records use `rank_old`/`rank_new` (strings like `"RB12"`); the section renderer parses the numeric tail for sorting and arrow direction.
- **Transaction reconciliation:** OurLads depth charts provide position. Only alerts on QB/RB/WR/TE/K. Dismissals are per-transaction, not per-player.
- **Depth chart diffs:** Track ALL positions for promotions/demotions/adds/removes/team changes/position changes. The daily report uses `before_date=today` when looking up the prior snapshot so multiple same-day runs don't compare today against itself (zero diff).
- **OurLads names come from the player link:** since 2026-09-11 each cell also carries a `span.dc-key` (draft `24/1`, `CF25`/`SF25`, acquired-from `U/NYJ` `W/Bal` `T/Den`, position `WR^`) and an injury badge (`O`/`Q`/`IA`/`IR`); `get_text()` glued them onto the first name ("Rome24/1Q Odunze"), breaking every name join. `_cell_name_text` reads the `<a>`. The 09-11..09-17 snapshots are healed on load and in `diff_depth_charts` (`_heal_snapshot`, resolving all-caps reserve-list names against the other snapshot) — never rewritten on disk.

## Dashboard Pages

Sidebar is built by `dashboard/nav.py` with `st.navigation` (grouped, phase-aware); `dashboard/app.py`
is a thin router (nav → password gate → run). The gate (`dashboard/auth.py`) remembers a device via an
HMAC cookie (`nfl_agent_auth`; `remember_days` secret, default 90, 0 = off; changing the password signs
every device out). The cookie is written and read **in the browser** by the no-build component in `dashboard/auth_cookie/` — Streamlit Cloud's proxy strips cookies from the websocket handshake, so `st.context.cookies` (kept as a local fast path) is always empty there; the form is held back behind a "Checking whether this device is signed in…" line until the frame answers. Page scripts live in `dashboard/views/` — deliberately
not `pages/`: with a `pages/` directory, a deep link like `/roster_state` runs that script directly
without executing `app.py`, so `st.navigation` never registers and Streamlit shows its old alphabetical
menu. A page only exists if `nav.py` lists it. Hide rules: the four in-season
pages appear only when `season.phase == in_season`; Transcripts + Config only locally; Depth Chart
Manager only in the offseason (its in-season work is deferred, see `docs/depth_chart_manager_in_season.md`);
FantasyPoints only when a non-empty `data/raw/<date>/fantasypoints.json` exists in the last 14 days.
`url_path`s match the filename stems so old bookmarks keep working.

| Section | Page | Purpose |
|---------|------|---------|
| This Week | Home | In-season week hub: week / day role / working sheet, today's AM + evening run times, counts (roster moves, injury changes, inactives, audit alerts) linking to their pages, this week's games + byes. Offseason: info line + PDF export. Local pipeline runner lives in this page's sidebar (`dashboard/pipeline_runner.py`). |
| This Week | Daily Report | Report sections + Team Notes with clickable `[N]` citations; search, flagging. Caption shows week / day role / AM + evening run times; sections with 0 items open collapsed. Projection Alerts (transaction reconciler) only in the offseason. Line Movement pairs each market move with the day's news for that team/player. YouTube subsection appears only on locally-generated reports (`run_daily.py --include-yt-section`). |
| This Week | Team | Everything about one team (`?team=BUF` deep-links; still `team_view.py` so bookmarks hold). In-season: this week's game — spread / total / implied team total now vs open and your sheet's implied total vs the market (`line_insights.game_card`), line history — then the team's audit alerts, latest team notes with linked `[N]`, injury grid on the team's own report days, inactives, weekly projections with Δ PPR since the week's previous snapshot, player lines (market open → now, Move %, market vs you %; anytime TD in implied TDs, the sheet's unit; filter All / Moved 5%+ / 10%+ / 20%+), off-the-53 list + this week's roster moves, **practice-squad elevations** (this week's, with each player's n/3 season count; a club whose game is still ahead and has none simply elevated nobody), OurLads depth, earlier notes. A **Refresh all** control at the top dispatches every free collector (`FREE_TARGETS`), with the two paid odds buttons beside it. Offseason: notes history only. Loaders in `dashboard/team_data.py` normalize every source's team dialect. |
| This Week | Injury Report *(in-season)* | Weekly practice grid (Wed/Thu/Fri) + game status per listed player, source conflicts, **Refresh injuries** button. |
| This Week | Depth Attrition *(in-season)* | 32 teams × QB/RB/WR/TE/OL/DT/EDGE/LB/CB/S heat map of which Week-1 depth-chart slots are down (IR from earlier weeks included; Q/D/DNP partial), sorted by total depletion; click a row for the slot-by-slot detail (status, since, back-by week, missed weeks, next man up) with this week's opponent side by side. |
| This Week | Inactives *(in-season)* | Game-day inactives from ESPN per-game rosters, skill-position filter, **Refresh inactives** button. |
| This Week | Roster State *(in-season)* | **Practice-squad elevations** first — a **Refresh rosters** button (rosters + elevations) carrying the last-collected time, this week's count, how many were declared today, clubs reported, and which clubs whose game is still to come have none yet (`team_data.elevation_status`; a club may simply have elevated nobody), filterable by team and position. Then IR/PUP/NFI/SUS/PS standing per player (return eligibility, elevations used) + recent roster-event feed. |
| This Week | Projection Audit *(in-season)* | Latest audit alerts with severity/type filters, per-alert dismiss + note, restore; cloud "Save dismissals to repo"; **Refresh everything** (re-collect every source, then re-run the audit against it). |
| This Week | Line Movement *(in-season)* | **Refresh lines** button (re-reads the odds sheets, 0 credits), then **Pull game lines (9 credits)** and **Pull player props (~550 credits)** — disabled with the reason when the ledger budget says no (credits left, today's / this week's props count shown above them); the stale banner says which half is stale ("props stale …; game lines from … via the Odds API"). Then a **Moved since** selector (Open / Yesterday's report / Latest pull) that every tab follows. **Movement** first: a diverging bar chart + table of every team's implied-total move with why (total vs spread part), your sheet vs the market as its own table, and player lines that moved — one row per player, stats grouped, ▲/▼, toward/away from your projection (played games left out). Then game lines vs the baseline / sharp / your sheet, all player lines (Move % and market-vs-you % so receptions and yards compare; ranked by move ÷ stat threshold; anytime TD in implied TDs; per-row precision via `dashboard/prop_view.py`), market-vs-projection flags, and **Recent pulls** (each odds pull's changes). Reads `data/odds/` only — never spends a Sheets read on a rerun. |
| Sources | Twitter Report | Date-range picker → on-demand LLM summary of insider-list tweets: LLM team attribution (places tweets even with no team named), same-story clustering, `[N]` citations to the tweet account, plus a pop-open raw tweet list. Cached. |
| Sources | YouTube Report | Date-range picker → on-demand LLM summary of pushed transcripts (press-conf summary + per-team bullets). Cached per-session. |
| Sources | Podcast Report | Date-range picker → checkbox episode table → on-demand LLM summary of pushed podcast episodes (Episode Highlights + per-team bullets). Transcript-tag-first, show-notes fallback. Cached. |
| Projections & Depth | Projections | 7 tabs: Today's Changes, Fantasy Rankings, Weekly Summary, Transactions, Player Lookup, Player History, Team Projections. Phase-aware via `dashboard/projection_data.py`: preseason snapshots in the offseason, the weekly sheet snapshots in-season (players+kickers / Player_Projections output as "fantasy" / game rows as "teams"; Weekly Summary = this NFL week's first vs latest snapshot). Transactions tab is paused in-season (points to Projection Audit). |
| Projections & Depth | Depth Charts | Changes (promotions/demotions/position-changes/etc.) and team browser. In-season, reserve-list (IR/PUP/NFI/SUS) crossings are shown separately and within-bucket shuffles hidden. |
| Tools | Flagged | Items you've flagged across reports |
| Tools | Trends | Historical patterns & cost tracking |
| Tools | Digest | Weekly rollup reports (manual generate; no scheduled producer) |
| Tools | Transcripts *(local)* | Raw press-conference transcripts with bulk-ZIP download, NotebookLM push, backfill |
| Tools | Config *(local)* | Edit sources.yaml, settings.yaml |
| Tools | Depth Chart Manager *(offseason)* | Reconcile the master Depth Chart sheet against agent data |
| Tools | FantasyPoints *(when data exists)* | Searchable archive of FP articles |

Tab bodies on Projections and Depth Charts are wrapped in `_render_*()` functions so an empty state
`return`s instead of `st.stop()` (which used to blank every later tab).

## Scheduling

- Windows Task Scheduler: `NFL_News_Agent_Daily` at 6:00 AM (news pipeline)
- Windows Task Scheduler: `NFL_News_Agent_Elevations` — Sat/Sun/Wed, every 45 min from 4:15 PM (Sat
  until 8 PM, the others until 7 PM) — dispatches `inactives.yml` = "Game-day inactives + elevations"
  (`scripts/run_elevations.bat`; register with `setup_scheduler.py create-elevations`, triggers in
  `ELEVATION_TRIGGERS`). Elevations are declared at 4:00 PM ET the day before a game (Sat for Sunday,
  Sun for Monday, Wed for Thursday) and must be known that night; `inactives.yml`'s own crons plus the
  daily 21:34 UTC PM run are the fallbacks, but GitHub fires this repo's crons a median 242 minutes
  late, so the local dispatch is what makes the deadline deterministic. It **repeats** because ESPN
  publishes clubs gradually: at 5:47 PM on 2026-09-19 only 16 of 30 clubs playing the next day had
  one recorded, 26 by the evening.
- Windows Task Scheduler: `NFL_News_Agent_Injuries` — Wed/Thu 5:00 PM, Fri every 45 min 3:45–6:45 PM,
  Sat 4:30 PM — dispatches `injuries.yml` (`scripts/run_injuries.bat`; register with
  `setup_scheduler.py create-injuries`, which builds a multi-trigger task via `INJURY_TRIGGERS`).
  Clubs post practice reports ~3:30–5 PM ET and Friday's carries the Sunday designations (Saturday's
  the MNF ones, Wednesday's the TNF ones); the 21:34 UTC PM cron actually starts ~7:15–8 PM ET, so
  without this the designations reached the dashboard in the evening. `injuries.yml` =
  `run_afternoon.py --injuries-only` (injury sources + audit, `run="injuries"`, folded into today's
  report, never a skeleton) with Wed–Sat afternoon crons as fallback. `latest_audit` picks the
  newest day's audit by its `generated_at`, not its file name (am < gameday < injuries < pm
  alphabetically).
- Windows Task Scheduler: `NFL_News_Agent_YT_Backfill` at 5:30 AM (YouTube catch-up; runs first so transcripts are on disk before the news task). Captions-only by default for fast unattended runs; pushes new YouTube files to master via `git push`. **It then dispatches the cloud daily pipeline** (`gh workflow run daily.yml`) — this is the pipeline's *primary* trigger, because GitHub fires this repo's crons 3-5 hours late (median 242 min) while a dispatch starts in seconds. Runs unconditionally, since the cloud report ignores transcripts and a backfill failure must not also cost the day's report.
- GitHub Actions: `.github/workflows/in_season_pm.yml` cron 21:34 UTC (in-season only; reads `season.phase` first and exits when offseason). Runs `scripts/run_afternoon.py` and commits `data/roster data/injuries data/audit data/weekly_projections data/schedule data/reports data/depth_charts data/raw data/logs`. `daily.yml` force-adds the same new dirs.
- Odds: **no schedule of its own.** `collectors/odds_collector.py` reads the sheets the
  `NFL Odds` project already publishes, inside the daily pipeline (Step 2c), the afternoon
  run, the injuries refresh and the game-day inactives cron. That project pulls Tue 9a / Thu 4p /
  Sat 9p / Sun 11:45a + 7:30p / Mon 7:30p ET, so *props* movement resolution is its cadence.
  Game lines are fresher: each of those runs first pulls them from The Odds API (9 credits,
  `odds.api.game_lines.auto_runs`, at most once per `auto_min_gap_minutes`) — needs the
  `ODDS_API_KEY` repo secret on `daily.yml`, `in_season_pm.yml`, `inactives.yml`, `injuries.yml`
  and `refresh.yml` (without it the pull logs "no ODDS_API_KEY" and the sheet read proceeds).
  The props button additionally needs `NFL_ODDS_GH_TOKEN` (fine-grained PAT on
  `cwecht15/nfl-odds`, Actions: Read and write) on `refresh.yml`.
- GitHub Actions: `.github/workflows/podcasts.yml` cron 11:26 UTC (after the daily pipeline). Runs `scripts/collect_podcasts.py` on CI — RSS-only, no Whisper/yt-dlp, so it needs no local machine and no API keys — then force-adds only `data/raw/<date>/podcast.json` + `data/podcast_seen.json` and pushes to master (`[skip ci]`, rebase-retry). `workflow_dispatch` allows a manual run with an optional `lookback_hours`. (Unlike YouTube, which can't run on CI, so it stays a local scheduled task.)
- Twitter: collected inside the **cloud** daily pipeline (`daily.yml`) — `run_daily.py` gates it to CI-only (`GITHUB_ACTIONS`) so the local task doesn't also pull/bill. `.github/workflows/twitter.yml` is `workflow_dispatch`-only (manual backfill), NOT a scheduled cron. Needs the `TWITTERAPI_IO_KEY` repo secret.
- `daily.yml` cron is **10:41 UTC and a fallback only** — it covers days the local machine is off. Its first step skips the whole run when today's Eastern-dated report already exists, so the cron never re-spends ~$0.46 of tokens overwriting what the 5:30 AM dispatch built. A manual `workflow_dispatch` is never skipped.
- **Concurrent runs no longer lose their data.** Two workflows that start in the same second slip
  past the shared `daily-pipeline` concurrency group (the local tasks catch up together after the
  PC wakes, and dispatch at once). Both then write `data/reports/<date>.*`, and the loser's push
  is rejected; a plain `git rebase` stopped on the conflict and the run exited 1 with its work
  discarded — that is how a Saturday batch of elevations was lost on 2026-09-19. Every
  data-committing workflow now rebases with `-X theirs` (favouring the commit being replayed,
  i.e. this run's own output) and aborts+retries rather than failing.
- **On demand (local):** `scripts/refresh_now.bat` dispatches both time-sensitive workflows (injury
  report / designations and elevations + inactives) in one go; `setup_scheduler.py shortcut` puts it
  on the Desktop with a **Ctrl+Alt+N** hotkey. The two runs serialize on the `daily-pipeline`
  concurrency group, so the second waits rather than racing the first.
- **On demand (cloud):** `.github/workflows/refresh.yml` — **`workflow_dispatch` only, no cron.**
  Runs `run_afternoon.py --only "<targets>"` and commits `data/{roster,injuries,inactives,audit,odds,reports,raw,logs}`
  — deliberately *not* `weekly_projections` / `schedule` / `depth_charts` (no refresh target writes
  them) or `pipeline_status.json` (a CI pid in the repo would confuse the local runner's liveness
  check). Dispatched by the dashboard's Refresh buttons through `dashboard/_workflow_dispatch.py`,
  which needs the `GITHUB_PAT` Streamlit secret to carry **Actions: Read and write** on top of the
  Contents permission the Save-to-repo buttons already use; with no PAT but a local `gh` it shells
  out like the `.bat` dispatchers. `POST /dispatches` answers 204 with no run id, so the helper
  mints a nonce, passes it as an input, and `refresh.yml` carries it in its `run-name:` — the API
  returns that as `display_title`, which is how a dispatch finds its own run instead of guessing at
  "newest". It shares the `daily-pipeline` group, so a refresh queues behind an in-flight run; a
  third dispatch cancels the *pending* one, which is why the UI reads `cancelled` as "superseded by
  a newer refresh" rather than as a failure. Guardrails: a process-global 180 s cooldown (one
  process serves every visitor, so it throttles the workflow rather than one tab), a hard in-flight
  gate, and an optional `st.secrets["refresh_password"]` that stays open while unset.
- All crons sit on odd minutes on purpose. Top-of-the-hour is the most oversubscribed slot GitHub has, and every :00 cron in this repo was running hours behind.
- `StartWhenAvailable: true` — catches up on missed runs
- `InteractiveToken` logon — must be logged in (screen lock OK)
- Dashboard has a manual run button with live step-by-step progress

## Data Layout

```
data/
  raw/YYYY-MM-DD/          rss.json, web.json, reddit.json, youtube.json
  reports/YYYY-MM-DD.*     .json + .html daily reports
  projections/YYYY-MM-DD/  players.json, fantasy.json, teams.json
  projections/changelog.csv
  projections/transaction_overrides.json
  depth_charts/YYYY-MM-DD.json
  schedule/<year>.json                  in-season: cached Schedule tab
  weekly_projections/<season>/wk<NN>/<primary|secondary>/<date>/{players,games,output,kickers,meta}.json
  weekly_projections/<season>/active.json, weekly_projections/changelog.csv
  roster/nflverse/<date>.json, roster/events.jsonl, roster/state.json
  injuries/<season>/wk<NN>.json
  inactives/<season>/wk<NN>.json, inactives/espn_athletes.json
  odds/<season>/wkNN.json                accumulating market lines + prop movement
  odds/api_usage.json                    Odds API ledger (every direct pull + last quota; drives the props budget)
  attrition/<season>/baseline.json       frozen Week-1 depth slots (+ optional baseline_overrides.json)
  audit/<date>-<am|pm|gameday>.json
  projections/audit_dismissals.json
  transcripts/
  logs/YYYY-MM-DD.log
  pipeline_status.json     written during runs for dashboard progress
```
