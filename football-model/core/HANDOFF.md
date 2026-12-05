# HANDOFF - core model (Nov 28 2026). Read the repo-root CLAUDE.md first, then this.

Branch `claude/modest-galileo-zg0mve`. **Only `football-model/core/` makes picks.** Chris, Nov 28: "There should be
no old models picking anything." v2-v11, run.py and the old cards exit with a RETIRED message.

## Files
| File | What |
|---|---|
| `core/PROTOCOL.md` | Every rule, written BEFORE each result (amendments 1-19 so far) |
| `core/RESULTS.md` | Every result, passes and fails, with cautions |
| `core/data.py` | Downloads (cfbfastR, CFBD lines/talent/returning/venues, nflverse, ESPN) into `data/core/` |
| `core/cfb.py`, `core/nfl.py` | Game models (8 opponent-adjusted stats incl. defense, QB, Elo/talent/returning/rest/travel (college), injuries/starters/weather (NFL), the line) |
| `core/card_cfb.py EVENT_ID ...` | College card: every check it can do; logs `core/picks/log.csv` |
| `core/card_nfl.py` | NFL card (same idea; ESPN injuries, QB, inactives, weather, teaser legs) |
| `core/props_card.py` | NFL props card (Nov 29): DK main lines from ESPN (sports.core.api.espn.com), tested props model, rule-6 checks, fair price (no DK prices on ESPN), logs core/picks/props_log.csv |
| `core/props_nfl.py` | NFL props test (every prop is a LEAN; DK beat it on 119 logged prices) |
| `core/picks/log.csv`, `core/picks/bets.csv` | Card picks / Chris's PLACED bets (real stake, DK slip) |

First run in a new container: `pip install pandas numpy pyarrow scikit-learn scipy`, then
`python football-model/core/data.py cfb 2014 2026` and `python football-model/core/data.py nfl 2006 2026` (a few minutes).

## Tested picks (core) - judged by the live record
- College spread 2+ pts off the DK line (in-season recalibrated): 56.3% / 54.7%.
- College total 2+ pts off the DK line (last-3-season median model): 53.1% / 57.2%.
- NFL 6-pt teaser leg on every dog +1.5..+2.5: 76.5% / 77.1% (needs 73.9% per leg at -120).
Everything else is a LEAN with its record. Many tests were run - luck is possible.

## Chris's choices / lessons
- Wants a pick on every game; do not say "no bet" - label it and skip only failed checks.
- Dislikes Unders (old models picked them and they lost): NFL totals stay on the original (Over-leaning) model.
- Thinks old seasons matter less (league changes): the recent-only fit worked for college totals; NFL got worse.
- Game-day observations (QB news, weather) are a check - he was right on KC@BUF weather and Texas A&M's two QBs.
- College has NO injury/lineup data: every college pick says so; Chris checks the starting QB.

## Live record
Nov 27 college card: spreads 1-1, winners 2-0, totals 0-2 (old Over-leaning college totals; now median).
Chris's bets: MIN@WIS teaser Wis -2.5 / Over 30.5, $5 at -115, WON $9.34.

## Open
- Scheduled tasks: "NFL game-day picks - Thu/Mon night" DISABLED Nov 28. "NFL game-day picks - Sunday" still
  ENABLED and points at the retired v5/gameday.py (disabling was blocked by the session's permission check) -
  it will only print RETIRED until Chris disables it or approves repointing it to core/card_nfl.py.
- B (sharp-price comparison): needs env var ODDS_API_KEY in the cloud environment settings (credits were 0 Nov 26).
- Ideas not yet tried: drive-by-drive simulation for totals.
- Dec 4 (Chris: "Do all three"): (1) OPENING-LINE test (amendment 46): NFL spreads vs the opener 54.3% (2024-25 ESPN BET) /
  64.9% (2026 DK), passes; leak check clean for QB/line moves, injuries not checked; 2025 lost - PROMISING, NOT PROVEN.
  Chris DECLINED early-week cards (Dec 4: too far ahead for injuries and non-starters). Do NOT propose early cards again.
  (2) Chris's LIVE bets and (3) his READS are logged with `python core/log_entry.py live|read ...` into core/picks/log.csv
  (markets live_spread/live_total/live_winner, chris_read on any market); core/scoreboard.py grades them with profit per $1.
  LIVE BETS (Chris, Dec 5: "Yes, log my live bets"): log EVERY live bet Chris reports, the same turn, with log_entry.py live; put the
  game clock/score and his reason in --note (e.g. "clock-killing: Toledo running, up 10 Q3") so each kind of read can be graded
  separately. Background: amendment 48 (pregame game-script totals) failed - his in-game read can only be proven from these logs.
- cfbfastR 2026 play-by-play lags (ended at week 12 on Nov 27) - the card prints the last week it has.
- Open-Meteo is rate-limited some days; v9 Miami weather re-fetch is moot (v9 retired).

## Tool choices APPROVED by Chris (Nov 30: "Do all 7") - change only with Chris's OK
1. PROP PLAY: up to 2 per game, ranked by model chance vs the -110 break-even (DK prop prices are unknown).
2. Too-good-to-be-true (6j) measured against -110 instead of DK's real price.
3. Teammate Out (6c): who "inherits" - WR/TE out -> the team's pass catchers (rec yds, receptions, TD); RB out -> the RBs.
4. Parlay card: 3 legs per parlay; order total -> spread -> prop -> TD; each leg used once; best edge first.
5. Parlay card: O/U props need model chance above -110 break-even; TD props have no cutoff.
6. Parlay card: the BAD WEATHER line does not block a game's spread/total (rule 6e names only prop Overs).
7. Props grading: a player missing from ESPN's box score = 'dnp' (void), not a loss.

Still open (proposed Nov 30, NOT approved): A) keep anytime TDs out of parlays (would change #4); B) totals with edge <0.5 out of
parlays, labelled coin flip; C) test the prop Under lean on Chris's logged DK prices before any model change.

Props model (Dec 1, Chris): KEEP the current props model after amendment 34 - see core/RESULTS.md.

Props scope (Dec 1, Chris): RECEPTIONS props only on the props card and in parlays; passing/rushing/receiving yards props dropped
(amendment 39). Anytime TD props are off as well (literal reading of 'receptions props only') - Chris can turn them back on.

- READ GATE (Chris approved Dec 4). OPEN choices (Claude's, for Chris to confirm): a total read blocks only the opposite total; a spread/winner read on a team blocks the OTHER team's spread and teaser leg; reads do not block props (no prop reads yet); any logged read for that game's kickoff counts.

## Dec 5: game-script FINDING LEAN on the NFL card (Chris: "Add it to the NFL card as a lean")
core/gamescript.py + card_nfl.py: favorite by 3+ whose lead pass rate over expected (up 8+, Q3-4, last 16 games) is in the bottom
25% -> prints "GAME-SCRIPT LEAN (finding, NOT proven)" on the UNDERDOG with the 47 record read from results/style_tests.txt;
logged as market gs_spread, graded by scoreboard.py. OPEN CHOICES (Claude's, listed for Chris - not yet approved):
it is a separate line, NOT in >> PLAY and NOT a parlay leg; when it is opposite the >> PLAY spread the card says so and keeps
both; it counts toward the 3-bet cap if Chris bets it; road favorites are not excluded (6b failed for them 2011-17).
NFL nflverse files (pbp etc.) now also refresh every 6 h for the current season (same stale-cache bug as college).
