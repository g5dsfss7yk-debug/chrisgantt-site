# core - results (rules: core/PROTOCOL.md, committed first at 0b71264 / cd85c81)

## College game model (`python core/cfb.py test`, core/results/cfb_test.txt)
Walk-forward, every game predicted only from earlier games. Rating memory chosen on EARLY only: H = 4 (H 4/8/16 gave
almost the same error: 513.0 / 513.1 / 513.1). EARLY 2017-22 at the median closing line, LATE 2023-26 at DraftKings only.

| Bet | EARLY 2017-22 | LATE 2023-26 | p | Result |
|---|---|---|---|---|
| Spread, all games | 50.6% of 5305 | 51.1% of 3789 | 0.999 | LEAN |
| Spread, edge 2+ | 53.6% of 535 | 56.2% of 288 | 0.114 | LEAN - above 52.4% both periods, but not proven (p > 0.05) |
| Spread, edge 4+ | 50.0% of 70 | 50.0% of 46 | | LEAN (too few) |
| Total, all games | 50.0% of 5233 | 51.4% of 3708 | 1.000 | LEAN - 76% of picks are Overs |
| Total, edge 2+ | 48.8% of 606 | 50.5% of 315 | | LEAN |
| Total, edge 4+ | 10/17 | 21/27 | | LEAN (too few) |
| Winner, 3%+ value | ROI +6.0% (296) | ROI +0.5% (393) | 0.313 | LEAN |

**Nothing passed. No college TESTED PICK.**

## Found after the fact (not part of the pass rule)
EARLY walk-forward squared error, margin / total: line only 243.3 / 269.3; line + all 8 stats 244.0 / 270.0;
stats only (no line) 383.3 / 310.2. Adding any single stat to the line (pass or rush EPA, success, turnovers/takeaways,
sack rate, explosive plays, return TDs, pace) changed the error by less than 0.2 - none beat the line alone.
Meaning: the closing line already prices team strength, defense, takeaways and pass rush; this model's ratings add
nothing on top of it. The old "spread edge 2+" idea came out above 52.4% again (53.6% / 56.2%) but is not proven.

## College + all variables (amendments 2-5; core/results/cfb_test2_firstqb.txt). LATE was seen once before.
Added: QB (value, backup, change), Elo, talent, returning production, rest, travel - with the 8 stats and the line.
| Bet | EARLY 2017-22 | LATE 2023-26 | p | Result |
|---|---|---|---|---|
| Spread, all games | 50.6% of 5305 | 52.8% of 3789 | 0.959 | LEAN |
| Spread, edge 2+ | 54.0% of 1064 | 54.8% of 438 | 0.078 | LEAN - above 52.4% both periods, not proven |
| Spread, edge 4+ | 55.8% of 181 | 48.0% of 50 | | LEAN (too few late) |
| Total, all games | 50.3% of 5233 | 52.1% of 3708 | | LEAN - 70% / 68% Overs |
| Total, edge 2+ | 47.2% of 869 | 55.3% of 349 | | LEAN |
| Winner, 3%+ value | ROI +19.8% (342) | ROI +0.7% (480) | 0.063 | LEAN |
EARLY squared error: margin 244.2 / total 270.4 vs line + 8 stats 243.2 / 269.8 vs line alone 243.3 / 269.3.

**Withdrawn run (leak, amendment 5):** with "starter = most dropbacks" (in-game information) spread edge 2+ was
53.9% / 57.0% (p=0.008) and winner ROI +16.4% / +7.7% (p=0.011) - both "passed". With the starter known at kickoff
(first dropback) both fail. That run is NOT a result; kept in core/results/cfb_test2.txt only as the record.

**Bottom line: still no college TESTED PICK.** Spread edge 2+ is above break-even for the fourth build in a row
(v2 55.2% / 54.3%; core 53.6% / 56.2%; core+all 54.0% / 54.8%) but no run has proven it.

## NFL game model (amendments 6-8; `python core/nfl.py`, core/results/nfl_test.txt). Every season was used by old builds.
H = 4 chosen on EARLY (4/8/16 nearly equal). EARLY 2011-17, LATE 2018-26, nflverse closing lines.
| Bet | EARLY 2011-17 | LATE 2018-26 | p | Result |
|---|---|---|---|---|
| Spread, all games | 49.5% of 1817 | 50.9% of 2336 | 0.997 | LEAN |
| Spread, edge 2+ | 52.4% of 576 | 52.8% of 176 | 0.487 | LEAN |
| Spread, edge 4+ | 54.3% of 116 | 2 of 5 | | LEAN (too few) |
| Total, all games | 49.3% of 1851 | 50.4% of 2373 | 0.999 | LEAN - 62% Overs |
| Total, edge 2+ | 52.3% of 619 | 55.0% of 327 | 0.306 | LEAN |
| Winner, 3%+ value | ROI -7.7% (836) | ROI +4.1% (505) | 0.814 | LEAN |
| **T: 6-pt teaser leg, dog +1.5..+2.5** | **76.5% of 230** | **77.1% of 402** | **0.047** | **TESTED PICK** (needs 73.9%) |
| P: price gap 1+ pt | 50.5% of 994 | 47.8% of 1098 | 0.999 | FAIL |
| W: Under, game-book wind 15+ | 55.6% of 162 | 57.2% of 159 | 0.085 | FAIL - above break-even, not proven |

EARLY squared error, margin / total: line only 175.9 / 175.2; full model 179.4 / 179.8 - the full model (8 stats,
QB, starters out, questionable, rest, weather, division) is WORSE than the closing line alone. Largest weight:
QB value (+7.2 margin per EPA/dropback). Only the teaser leg (a rule, no model) passes.
Differences from the old tests: price gap failed here (old v4: 53.9% / 53.9%, a different conversion); wind Under
here has no rain/snow (not in nflverse schedules) and only game-book wind.

## NFL props (amendments 9-10; core/results/props_nfl.txt = first run, props_nfl_floor.txt = with DK line floor)
Half-life HP = 4 chosen on EARLY. Fit on EARLY 2014-19 only, checked on LATE 2020-26. Test line = player's last-8
mean rounded to x.5 (TD 0.5). "Naive" = the EARLY share of Overs at that kind of line.
| Stat | Beats naive (both periods) | LATE worst calibration gap, first run / with floor | Calibrated? |
|---|---|---|---|
| Passing yards | yes | 6.5 / 6.5 pts | no |
| Rushing yards | yes | 50.1 (bug: lines of -0.5/0.5 yds) / 4.3 pts | yes, with floor |
| Receiving yards | yes | 4.8 / 17.2 pts | no (with floor) |
| Receptions | yes | 9.4 / 5.1 pts | no (just over 5) |
| Anytime TD | yes | 19.6 / 19.6 pts | no - under-predicts the top scorers (said 42%, hit 62%) |

**DK check (the only test against real DK prices):** 119 of Chris's logged DK prices (Nov 25-27 2026, before
kickoff): Brier model 0.2290 vs DK 0.2134 - **DK's prices were more accurate than the model.** Overs hit 33.6%;
the model said 38.0%, DK said 45.2% (DK's Over prices carry the vig). Too few to be final; same direction as the old
v10 finding (DK beat the model on day 1).
Stopped after amendment 10: further fixes after seeing results would be tuning to the test.

## College 6-pt teaser legs (amendment 11; core/results/teaser_cfb.txt). Need 73.9% per leg.
| Rule | EARLY 2017-22 | LATE 2023-26 (DK) | Result |
|---|---|---|---|
| C1 every dog +6 | 66.4% of 5483 | 66.9% of 3836 | FAIL |
| C2 every favorite +6 | 64.5% of 5456 | 65.6% of 3823 | FAIL |
| C3 dogs +1.5..+2.5 | 72.8% of 427 | 68.8% of 480 | FAIL |
| C4 favorites -7.5..-8.5 | 69.6% of 270 | 70.7% of 246 | FAIL |
No college teaser leg reaches 73.9% in either period; by spread size, every group is 64-70%. Big college spreads
(over 14) teased: dogs 65.6% / 65.5%, favorites 64.3% / 65.6%.

## LINE-FREE game models (amendment 12; core/results/linefree.txt). No betting line in the model.
| | College 2017-22 / 2023-26 (DK) | NFL 2011-17 / 2018-26 |
|---|---|---|
| Spread, all games | 49.7% / 51.3% | 51.8% / 51.2% |
| Spread, edge 4+ | 49.9% / 52.5% | 52.4% / 53.6% |
| Spread, edge 7+ | 50.6% of 1290 / 52.5% of 981 | 55.2% of 125 / 58.0% of 69 (p=0.163, too few to prove) |
| Total, all games | 50.4% / 50.9% (68% Overs) | 51.1% / 50.5% |
| Winner, 3%+ value | ROI -0.1% / -8.8% | ROI -2.2% / -5.9% |
**Nothing passes.** Without the line the models predict scores worse (college squared error margin 287.5 vs 244.9
with the line; NFL 188.6 vs 179.4) and pick no more winners against the spread. Line-free college totals lean Over
68-79% of the time. Only possible lead: NFL line-free spread edge 7+ (55.2% / 58.0%), 194 bets in total - not proven.

## NFL player value out (amendment 13; core/results/players_nfl.txt). Fit from 2013; EARLY 2014-17, LATE 2018-26.
Adding player value out (skill-player EPA, defender impact plays, OL starters out, Questionable value) made the model
WORSE: EARLY squared error margin 179.1 -> 182.0 (with the line), 189.8 -> 192.9 (no line). Spread hit rates fell
(all games 50.0% / 49.8% -> 48.8% / 49.5%). Nothing passes. The only number above 60%: no-line total edge 7+
(62.2% / 61.2% without player values; 54.2% / 67.2% with) - 74-138 bets, under the 100-per-period rule, and it moves
around between runs (amendment 12 with other seasons: 50.7% / 56.8%) - noise until it holds on new games.

## Totals Over-bias fix (amendment 14; core/results/totals_fix.txt). Chosen on EARLY: M (median regression), both leagues.
| | Original (least squares) | Median fix |
|---|---|---|
| College totals, all games | 50.3% / 52.1%, Overs 70% / 68% | 50.7% / 51.6%, Overs 45% / 50% - **bias fixed** |
| College totals, edge 2+ | 47.2% / 55.3%, Overs 89% / 74% | 50.3% / 53.0%, Overs 40% / 47% |
| NFL totals, all games | 49.3% / 50.4%, Overs 62% / 62% | 50.6% / 51.3%, Overs 55% / **37%** |
| NFL totals, edge 2+ | 52.3% / 55.0%, Overs 67% / 66% | 51.1% / 52.0%, Overs 53% / **20%** |
College: the median fix removes the Over lean (LATE 50% Overs) at the same hit rate. NFL: it OVER-corrects in
2018-26 (37% Overs, 20% at edge 2+) - the bias flips to Unders; rule says NOT fixed. Nothing passes as a tested pick.

## Recent-seasons-only fit (amendment 16; core/results/recent.txt). Weights fit on the last 3 seasons.
| | All seasons (current) | Last 3 seasons only |
|---|---|---|
| NFL spread, all games, 2021-23 / 2024-26 | 50.5% / 52.1% | 49.3% / 49.2% |
| NFL total, all games | 49.2% / 51.4% | 49.5% / 49.8% |
| College spread, all games, 2020-22 / 2023-26 | 51.5% / 52.8% | 50.1% / 53.1% |
| College spread, edge 2+ | 56.1% of 289 / 54.8% of 438 | 51.0% / 54.2% |
| **College total, edge 2+** | 50.9% / 53.0% | **53.1% of 1249 / 57.2% of 887, p=0.015 - TESTED PICK** (Overs 56% / 65%) |
NFL: recent-only is worse on every line - it stays on the all-seasons fit. College: the total edge 2+ rule passes with
the last-3-season fit (median total model). CAUTION: 2023-26 college games have been looked at in several runs today,
and many bet types were tested - one pass among many can be luck. It must hold up on new games (live scoreboard).

## Different angles (amendment 18; core/results/approaches.txt). Recent periods: NFL 2021-23 / 2024-26, college 2020-22 / 2023-26.
(The printed "57%+" rows are the 58% threshold - label rounding only.)
| | NFL | College |
|---|---|---|
| Current card model, spread edge 2+ | 52.5% of 40 / 35.3% of 17 | 56.1% of 289 / 54.8% of 438 (p=0.063) |
| 1a era fit, spread edge 2+ | 47.3% / 45.0% | 56.1% / 53.5% |
| **1b in-season recalibration, spread edge 2+** | 50.8% / 37.3% | **56.3% of 332 / 54.7% of 570, p=0.042 - TESTED PICK** |
| 1b, total edge 2+ | 53.2% / 55.4% (too few) | 52.2% / 54.7% |
| 2 classifier (best rows) | totals 58%+: 54.5% / 52.4%, last-3 training | totals 58%+: 54.1% / 50.3% |
NFL: nothing passes - the classifier picked spreads worse than a coin flip (45-48%). College: in-season recalibration
passes for spreads 2+ points off the line; the era fit and the classifier do not help.
HONEST CAUTION: this run had about 60 tests; at p < 0.05 two or three passes are expected from luck alone. What is more
convincing than any one p-value: college spreads 2+ points off the line have been above 52.4% in EVERY build
(v2 55.2/54.3; core 53.6/56.2; all variables 54.0/54.8; recent 56.1/54.8; recalibrated 56.3/54.7).

## Portal-era ratings (amendment 20; core/results/portal.txt)
Evidence (team strength only): season-to-season carry-over of college team strength fell from r = 0.49-0.60
(2017-23, most years) to 0.40 / 0.45 / 0.39 in 2024 / 2025 / 2026 - Chris's transfer-portal point holds in the data.
Down-weighting last season's games (k = 0.5, 0.25) did NOT help: 2024 error 504.0 (k=1) vs 504.3 / 504.3 - chosen k = 1,
card unchanged. Reason: by late season the ratings are already nearly all current-season (half-life 4 weeks); the
portal matters most in weeks 1-4. Next angle: incoming/outgoing transfer value (CFBD portal data) for early weeks.
Found after the fact: in 2025-26 the college card model picks home teams on 68% of spreads (89% at edge 2+) and is
over the DK total on 63% of games (72% at edge 2+), while Overs hit 48-49% - a late-season Over lean.

## Centered totals (amendment 22; core/results/balance.txt) - Over lean FIXED, both leagues
| | Over share before -> centered | All-games hit before -> centered |
|---|---|---|
| College 2020-22 / 2023-26 | 53% / 65% -> 52% / 50% (weeks 9+: 63% -> 49%) | 51.5% / 50.1% -> 51.8% / 51.1% |
| NFL 2021-23 / 2024-26 | 68% / 70% -> 52% / 49% (weeks 9+: 69% -> 46%) | 49.2% / 51.4% -> 51.2% / 51.7% |
Centered edge 2+: college 52.2% / 55.4% (p=0.14), NFL 55.4% / 50.6% - LEAN. Every season 2020-26 is 35-57% Overs.

## Re-check with corrected 2026 QB data (amendment 23) - college tested picks WITHDRAWN
College spread 2+ recalibrated: 56.3% / 53.8% (p=0.088, was 54.7% p=0.042). College total 2+ last-3: 53.1% / 53.9%
(p=0.148, was 57.2% p=0.015). Both now LEAN. Only NFL teaser leg remains a TESTED PICK.

## Centered spreads (amendment 26; core/results/balance_spread.txt)
College: current 50.7% / 53.3% (home 35% / 62%); rolling 51.9% / 52.7% (home 47% / 48%); slate 51.8% / 51.9% (home
50% / 50%) - balanced but lower in 2023-26, so by the rule none qualifies. NFL: current 50.5% / 52.1% (home 46% / 57%);
ROLLING 50.8% / 52.9% (home 51% / 50%) - qualifies, NFL card switched. All LEAN.

## Bet every model winner (amendment 31; core/results/winners.txt). Profit per $1 at the moneyline.
| | College 2020-22 / 2023-26 (DK) | NFL 2021-23 / 2024-26 |
|---|---|---|
| Every game | 1041-415, ROI -1.2% / 2620-971, ROI -3.1% | 560-291, -3.5% / 498-238, -1.9% |
| Heavy favorites (-300 or shorter) | -5.2% / -3.1% | -2.1% / -5.1% |
| -299 to +100 | -5.4% / -3.4% | -4.5% / -0.1% |
| Model picks the underdog | 43-23, +84.5% / 23-21, +11.2% (66 / 44 bets - under 100) | 4-2 / 0-3 |
| Value 3+ pts only | +57.4% / -0.3% | +13.9% / -11.0% |
FAIL: betting every winner loses in every college season 2021-26 (-1.1% to -4.8%) and most NFL seasons - the
vig on favorites eats the wins (Nov 28's +$10.26 was a good day). College games where the model picks the UNDERDOG
are the one interesting group (+84.5% / +11.2%) but too few bets, and the early number uses median listed
moneylines (can include stale prices) - treat as a bug until shown otherwise (rule 7f); tracked live.

## Nov 29 2026 - RB rushing with a backup QB (Chris's read: a QB out lifts the run game)
features(HP=4), RB/FB rushing-yards rows, backup = first-dropback starter with <4 earlier starts; test line = last-8 mean.
| seasons | n backup | RB rush yds vs own avg | carries vs avg | Over hit (regular QB) |
| 2014-19 | 524 | -0.8% | +0.7% | 36.6% (38.1%) |
| 2020-26 | 645 | -2.4% | +0.3% | 36.9% (38.6%) |
| 2024-26 | 207 | -5.1% | -0.4% | 39.1% (38.4%) |
No lift in the history. Chris chose (option 3): with the starting QB Out, RB rushing Overs are allowed, rushing Unders NOT VERIFIED.

## Nov 29 2026 afternoon props/parlays EXCLUDED (Chris)
The 3 afternoon parlays and every afternoon props_log row (NE@LAC, WAS@ARI, SEA@SF) are NOT counted in any model record:
the legs broke rule 6(b) (QB-out props allowed by my code) and later rows were re-run in-game. Marked `exclude` in core/picks/props_log.csv.

## Nov 29 2026 LV@CLE parlay - Chris chose to skip a rule
Tool parlay: Sampson Under 19.5 rush yds + Mendoza Under 18.5 rush yds. Chris added Jeudy (CLE) Under 2.5 receptions, skipping
the one-leg-per-team rule (6k) - his call, not a tool-built parlay; grade it separately from the parlay card.

## Nov 29 2026 - props with a BACKUP QB (features HP=4; backup = first-dropback starter <4 starts; test line = last-8 mean)
| stat | seasons | n backup | Over hit | model said | regular QB Over / model |
| receiving_yards | 2014-19 / 2020-26 / 2024-26 | 1747 / 2086 / 640 | 37.3% / 34.7% / 34.8% | 35.9% / 35.8% / 35.8% | 38.1/37.9, 37.3/37.8, 37.2/38.0 |
| receptions | 2014-19 / 2020-26 / 2024-26 | 1357 / 1628 / 496 | 38.0% / 36.2% / 35.3% | 37.0% / 36.5% / 37.0% | 39.7/39.7, 39.3/39.7, 39.4/40.0 |
| passing_yards | 2014-19 / 2020-26 / 2024-26 | 107 / 126 / 40 | 72.9% / 81.7% / 75.0% | 74.5% / 74.2% / 74.4% | (test line for a backup is his own tiny average - not comparable to DK) |
Chris chose: with a backup QB, passing, receiving, receptions and TD props are allowed (spread/total stay NOT VERIFIED).

## Nov 29 2026 LV@CLE - 3 parlays with rule 6k skipped (Chris)
Chris chose to skip the 3-bet cap and one-leg-per-team rule for this game: `parlay_card.py --skip-cap`. His call - not counted in the model record.

## Nov 29 2026 NFL - day review (graded from ESPN finals; core/props_grade.py, core/scoreboard.py)
Card game picks, all 10 games incl. SNF: winners 9-1, totals 8-2, spreads 4-6, teaser leg (SF +7.5) 1-0.
SNF LV@CLE: card spread/total/winner were NOT VERIFIED (LV backup QB) and all lost (LV won 16-13, total 29) - the check was right.
Props, clean lines only (not excluded): morning 47-43 O/U (Overs 17-5, Unders 30-38), TD Yes 22-81 (21%, model 17%); SNF 7-1 O/U, TD 1-10.
Afternoon props EXCLUDED (QB-out games, my rule miss): model 60%+ props went 17-25 there vs 13-10 in the morning - supports rule 6(b).
SNF parlays (rule 6k skipped by Chris, TD slotted into each by my parlay order): 0-3; non-TD legs 7-1, every parlay lost on a TD leg (or Mayer).

## Nov 30 2026 - amendment 32 C: props model Under lean vs DK (Chris's logged DK prices Nov 25-27)
    props (O/U, DK prices Chris logged Nov 25-27): 86
    model picks Under on 79%; DK leans Under on 48%; Unders actually hit 65%
    model Overs: 4-14 (22%)
    model Unders: 42-26 (62%)
    model 5+ pts MORE Under than DK: n=51, Under hit 61%, DK said Under 50%, model said 64%
    model 5+ pts MORE Over than DK:  n=8, Over hit 0%, DK said Over 43%, model said 57%
    Brier: model 0.2421 vs DK 0.2309
      passing_yards    n=  4 Under hit 25%  model said 58%  DK said 51%
      receiving_yards  n= 29 Under hit 72%  model said 56%  DK said 49%
      receptions       n= 36 Under hit 72%  model said 59%  DK said 54%
      rushing_yards    n= 17 Under hit 47%  model said 61%  DK said 49%
    Nov 29 morning DK lines (no prices): model Overs 17-5, Unders 30-38. Two small samples point opposite ways - no model change (information only).

## Nov 30 2026 MNF CAR@TB - 3 parlays with rule 6k skipped (Chris)
parlay_card.py --skip-cap at 6:49 CT. His call - not counted in the model record.

## Dec 1 2026 - amendment 33: props Under lean, raw vs slate-centered
    312 graded DK lines Nov 29+SNF: model said Over 43% avg, Overs hit 53%; model Under picks 112-107 (51%, model said 63%), Over picks 58-35 (62%).
    Nov 29 + SNF DK lines      raw      n=312 Unders 70% | picks 170-142 (54.5%) | 55%+ picks 55.0% of 220 | Brier 0.2710
    Nov 29 + SNF DK lines      centered n=312 Unders 51% | picks 163-149 (52.2%) | 55%+ picks 58.2% of 196 | Brier 0.2664
    Nov 25-27 DK-priced        raw      n=86 Unders 79% | picks 46-40 (53.5%) | 55%+ picks 61.0% of 59 | Brier 0.2421
    Nov 25-27 DK-priced        centered n=86 Unders 51% | picks 50-36 (58.1%) | 55%+ picks 51.7% of 58 | Brier 0.2657
    both                       raw      n=398 Unders 72% | picks 216-182 (54.3%) | 55%+ picks 56.3% of 279 | Brier 0.2647
    both                       centered n=398 Unders 51% | picks 213-185 (53.5%) | 55%+ picks 56.7% of 254 | Brier 0.2662
    Centering balances Over/Under (72% -> 51% Unders) at about the same hit rate. Not applied unless Chris decides.

## Dec 1 2026 - amendment 34 results (core/results/props_recent.txt)
    Amendment 34 - props refit on recent seasons, players books post props for. Checked on REAL lines.
      list ('espnbet', 2024): 7632 props, 272 games
      list ('espnbet', 2025): 5684 props, 194 games
      list ('dk', 2026): 6168 props, 178 games
    
    passing_yards: fit rows A (ESPN BET 2024) 495, B (DK-2026 players, 2023-24) 710
      2025 ESPN BET lines  CURRENT    n=  365 | model Over 45.9% vs actual 43.6% | Under picks  53% | picks 68.8% | 55%+ picks 71.6% of  310 | Brier 0.1962
      2025 ESPN BET lines  A espnbet  n=  365 | model Over 44.8% vs actual 43.6% | Under picks  57% | picks 68.5% | 55%+ picks 69.9% of  319 | Brier 0.1964
      2025 ESPN BET lines  B dk-list  n=  365 | model Over 46.0% vs actual 43.6% | Under picks  52% | picks 68.8% | 55%+ picks 72.6% of  310 | Brier 0.1963
      2026 DK lines        CURRENT    n=  322 | model Over 51.7% vs actual 52.2% | Under picks  34% | picks 47.2% | 55%+ picks 46.6% of  223 | Brier 0.2729
      2026 DK lines        A espnbet  n=  322 | model Over 52.8% vs actual 52.2% | Under picks  39% | picks 49.7% | 55%+ picks 50.2% of  231 | Brier 0.2714
      2026 DK lines        B dk-list  n=  322 | model Over 52.0% vs actual 52.2% | Under picks  39% | picks 48.8% | 55%+ picks 48.0% of  225 | Brier 0.2755
    
    rushing_yards: fit rows A (ESPN BET 2024) 1238, B (DK-2026 players, 2023-24) 2308
      2025 ESPN BET lines  CURRENT    n=  979 | model Over 31.7% vs actual 34.7% | Under picks  78% | picks 71.2% | 55%+ picks 75.3% of  869 | Brier 0.1801
      2025 ESPN BET lines  A espnbet  n=  979 | model Over 36.3% vs actual 34.7% | Under picks  70% | picks 72.1% | 55%+ picks 75.1% of  854 | Brier 0.1824
      2025 ESPN BET lines  B dk-list  n=  979 | model Over 34.9% vs actual 34.7% | Under picks  73% | picks 72.6% | 55%+ picks 75.4% of  861 | Brier 0.1816
      2026 DK lines        CURRENT    n=  928 | model Over 41.3% vs actual 45.2% | Under picks  76% | picks 51.8% | 55%+ picks 52.1% of  703 | Brier 0.2718
      2026 DK lines        A espnbet  n=  928 | model Over 53.5% vs actual 45.2% | Under picks  39% | picks 48.2% | 55%+ picks 47.7% of  633 | Brier 0.2823
      2026 DK lines        B dk-list  n=  928 | model Over 45.1% vs actual 45.2% | Under picks  66% | picks 51.5% | 55%+ picks 52.1% of  660 | Brier 0.2709
    
    receiving_yards: fit rows A (ESPN BET 2024) 2910, B (DK-2026 players, 2023-24) 5169
      2025 ESPN BET lines  CURRENT    n= 2035 | model Over 34.2% vs actual 35.6% | Under picks  75% | picks 71.4% | 55%+ picks 74.6% of 1762 | Brier 0.1809
      2025 ESPN BET lines  A espnbet  n= 2035 | model Over 37.0% vs actual 35.6% | Under picks  68% | picks 71.4% | 55%+ picks 74.8% of 1757 | Brier 0.1803
      2025 ESPN BET lines  B dk-list  n= 2035 | model Over 36.3% vs actual 35.6% | Under picks  71% | picks 71.1% | 55%+ picks 75.3% of 1716 | Brier 0.1811
      2026 DK lines        CURRENT    n= 2006 | model Over 43.9% vs actual 46.3% | Under picks  71% | picks 52.5% | 55%+ picks 52.7% of 1388 | Brier 0.2608
      2026 DK lines        A espnbet  n= 2006 | model Over 53.0% vs actual 46.3% | Under picks  37% | picks 50.7% | 55%+ picks 50.3% of 1393 | Brier 0.2655
      2026 DK lines        B dk-list  n= 2006 | model Over 48.6% vs actual 46.3% | Under picks  54% | picks 51.4% | 55%+ picks 51.8% of 1287 | Brier 0.2617
    
    receptions: fit rows A (ESPN BET 2024) 2632, B (DK-2026 players, 2023-24) 4331
      2025 ESPN BET lines  CURRENT    n= 1917 | model Over 43.4% vs actual 44.1% | Under picks  63% | picks 64.7% | 55%+ picks 68.1% of 1644 | Brier 0.2076
      2025 ESPN BET lines  A espnbet  n= 1917 | model Over 46.5% vs actual 44.1% | Under picks  56% | picks 65.0% | 55%+ picks 69.0% of 1577 | Brier 0.2067
      2025 ESPN BET lines  B dk-list  n= 1917 | model Over 46.4% vs actual 44.1% | Under picks  55% | picks 65.1% | 55%+ picks 68.4% of 1610 | Brier 0.2080
      2026 DK lines        CURRENT    n= 1852 | model Over 44.1% vs actual 46.0% | Under picks  72% | picks 55.5% | 55%+ picks 57.0% of 1398 | Brier 0.2543
      2026 DK lines        A espnbet  n= 1852 | model Over 49.9% vs actual 46.0% | Under picks  52% | picks 54.0% | 55%+ picks 56.2% of 1254 | Brier 0.2567
      2026 DK lines        B dk-list  n= 1852 | model Over 48.2% vs actual 46.0% | Under picks  55% | picks 53.8% | 55%+ picks 55.7% of 1299 | Brier 0.2567
    Read: 2026 DK lines (Chris's book, weeks 1-12, 6168 props) are the main check. 2025 ESPN BET hit rates (~70%) look too good
    (Overs hit only ~35% there) - treated as a likely line-data issue (rule 7f), not relied on.
    DECISION (Chris, Dec 1): "Keep current then" - props model unchanged (2014-19 fit, all players). Its Under lean stays
    (about 2 pts more Under than DK 2026 results); the card bias check keeps flagging it.

## Dec 1 2026 - amendment 35 (diagnostic): does the long average sink the Under picks? (DK 2026 lines)
    Current props model on DK 2026 lines (weeks 1-12): Under/Over picks split by LAST-3-games average vs DK line
      passing_yards    UNDER picks last-3 ABOVE line: 46.9% of   32 | last-3 at/below: 40.8% of   76
      passing_yards    OVER picks  last-3 ABOVE line: 46.8% of  111 | last-3 at/below: 52.4% of  103
      rushing_yards    UNDER picks last-3 ABOVE line: 54.2% of  323 | last-3 at/below: 54.5% of  385
      rushing_yards    OVER picks  last-3 ABOVE line: 42.9% of  189 | last-3 at/below: 48.4% of   31
      receiving_yards  UNDER picks last-3 ABOVE line: 55.9% of  701 | last-3 at/below: 53.0% of  721
      receiving_yards  OVER picks  last-3 ABOVE line: 45.5% of  517 | last-3 at/below: 67.2% of   67
      receptions       UNDER picks last-3 ABOVE line: 58.6% of  572 | last-3 at/below: 55.1% of  755
      receptions       OVER picks  last-3 ABOVE line: 52.3% of  430 | last-3 at/below: 53.7% of   95
    ALL (rush/rec/receptions/pass) UNDER picks: last-3 above line 56.3% of 1628 | at/below 53.6% of 1937
    share of Under picks where last-3 was ABOVE the line: 46%
    Read: no - Under picks hit MORE often when the last-3 average was above the line (56.3% vs 53.6%); hot recent form
    did not carry over (Over picks with last-3 above the line hit 43-52%). No model change.

## Dec 1 2026 - amendment 36 results (core/results/props_angles.txt)
    Amendment 36 - three non-average angles, DK 2026 lines (weeks 1-12). Over rate per group vs overall.
    
    passing_yards: n=328  overall Over 52.7%
      (1) cleared line in last 4: signal hit 46.9% of 194 (Over signal 44%) | Over rate by count: 0/4: 57% (23.0), 1/4: 53% (86.0), 2/4: 54% (131.0), 3/4: 51% (67.0), 4/4: 39% (18.0)
      (1) cleared line in last 6: signal hit 47.0% of 219 (Over signal 45%) | Over rate by count: 0/6: 83% (6.0), 1/6: 52% (31.0), 2/6: 53% (83.0), 3/6: 55% (105.0), 4/6: 53% (74.0), 5/6: 38% (21.0), 6/6: 25% (4.0)
      (1) cleared line in last 8: signal hit 47.3% of 222 (Over signal 45%) | Over rate by count: 0/8: 100% (1.0), 1/8: 71% (14.0), 2/8: 46% (35.0), 3/8: 56% (71.0), 4/8: 51% (98.0), 5/8: 52% (58.0), 6/8: 49% (35.0), 7/8: 67% (6.0), 8/8: 0% (2.0)
      (2) snap % last game: low 48.1% (79) | mid nan% (0) | high 53.8% (247)
      (2) target/carry share last game: low nan% (0) | mid nan% (0) | high 52.7% (328)
      (2) share ROSE last game: Over 33.3% (3) | FELL: Over 50.0% (4)
      (3) opponent defenders out: 0 51.4% (216) | 1 56.4% (94) | 2+ 50.0% (18)
    
    rushing_yards: n=988  overall Over 44.7%
      (1) cleared line in last 4: signal hit 48.3% of 598 (Over signal 41%) | Over rate by count: 0/4: 49% (84.0), 1/4: 48% (267.0), 2/4: 43% (366.0), 3/4: 43% (214.0), 4/4: 42% (33.0)
      (1) cleared line in last 6: signal hit 49.8% of 643 (Over signal 40%) | Over rate by count: 0/6: 55% (33.0), 1/6: 45% (113.0), 2/6: 45% (238.0), 3/6: 45% (299.0), 4/6: 43% (175.0), 5/6: 44% (75.0), 6/6: 33% (9.0)
      (1) cleared line in last 8: signal hit 50.0% of 704 (Over signal 41%) | Over rate by count: 0/8: 47% (15.0), 1/8: 56% (55.0), 2/8: 44% (146.0), 3/8: 43% (199.0), 4/8: 45% (221.0), 5/8: 44% (165.0), 6/8: 44% (90.0), 7/8: 35% (31.0), 8/8: 33% (3.0)
      (2) snap % last game: low 46.4% (317) | mid 42.9% (324) | high 44.8% (330)
      (2) target/carry share last game: low 44.1% (315) | mid 43.4% (343) | high 46.7% (330)
      (2) share ROSE last game: Over 43.8% (504) | FELL: Over 45.4% (467)
      (3) opponent defenders out: 0 44.2% (806) | 1 46.5% (159) | 2+ 52.2% (23)
    
    receiving_yards: n=2085  overall Over 46.1%
      (1) cleared line in last 4: signal hit 50.6% of 1264 (Over signal 45%) | Over rate by count: 0/4: 47% (147.0), 1/4: 47% (552.0), 2/4: 44% (771.0), 3/4: 49% (459.0), 4/4: 42% (106.0)
      (1) cleared line in last 6: signal hit 51.1% of 1357 (Over signal 43%) | Over rate by count: 0/6: 38% (48.0), 1/6: 43% (212.0), 2/6: 47% (510.0), 3/6: 45% (622.0), 4/6: 48% (391.0), 5/6: 44% (163.0), 6/6: 42% (33.0)
      (1) cleared line in last 8: signal hit 51.8% of 1442 (Over signal 43%) | Over rate by count: 0/8: 26% (23.0), 1/8: 46% (103.0), 2/8: 44% (255.0), 3/8: 47% (445.0), 4/8: 45% (489.0), 5/8: 47% (370.0), 6/8: 51% (173.0), 7/8: 43% (61.0), 8/8: 42% (12.0)
      (2) snap % last game: low 48.5% (647) | mid 43.7% (698) | high 46.7% (704)
      (2) target/carry share last game: low 48.5% (682) | mid 47.1% (707) | high 42.8% (696)
      (2) share ROSE last game: Over 45.3% (1034) | FELL: Over 47.1% (991)
      (3) opponent defenders out: 0 45.8% (1359) | 1 46.5% (602) | 2+ 47.6% (124)
    
    receptions: n=2069  overall Over 45.7%
      (1) cleared line in last 4: signal hit 53.3% of 1252 (Over signal 44%) | Over rate by count: 0/4: 48% (157.0), 1/4: 44% (547.0), 2/4: 43% (767.0), 3/4: 48% (449.0), 4/4: 62% (99.0)
      (1) cleared line in last 6: signal hit 55.1% of 1422 (Over signal 41%) | Over rate by count: 0/6: 41% (64.0), 1/6: 43% (260.0), 2/6: 42% (509.0), 3/6: 44% (541.0), 4/6: 52% (401.0), 5/6: 48% (159.0), 6/6: 62% (29.0)
      (1) cleared line in last 8: signal hit 55.6% of 1478 (Over signal 40%) | Over rate by count: 0/8: 31% (39.0), 1/8: 46% (140.0), 2/8: 38% (298.0), 3/8: 44% (410.0), 4/8: 45% (438.0), 5/8: 51% (344.0), 6/8: 50% (166.0), 7/8: 60% (72.0), 8/8: 44% (9.0)
      (2) snap % last game: low 46.8% (669) | mid 45.2% (661) | high 45.5% (703)
      (2) target/carry share last game: low 45.6% (686) | mid 47.8% (688) | high 43.6% (695)
      (2) share ROSE last game: Over 46.5% (1026) | FELL: Over 45.5% (985)
      (3) opponent defenders out: 0 45.8% (1350) | 1 46.9% (597) | 2+ 38.5% (122)
    Note: passing-yards 'share' rows are QB target share (meaningless) - ignore. Read: none of the three angles beats the
    plain base rate; on DK 2026 lines Overs hit 45-46% for rush/rec/receptions (Unders 54-55%). No rule proposed.

## Dec 1 2026 - amendment 37 results (core/results/props_moves.txt)
    Amendment 37 - DK 2026 prop line moves (open -> last), weeks 1-12. 6168 props, 100% with an opening line.
    
    passing_yards: n=322  overall Over 52.2%
      Over rate by move: down 2+ 50.4% (119) | down <2 46.7% (15) | no move 56.2% (16) | up <2 53.3% (30) | up 2+ 53.5% (142)
      FOLLOW THE MOVE (moved props): 52.0% of 306
      model pick when it AGREES with the move: 49.3% of 146 | DISAGREES: 45.6% of 160
    
    rushing_yards: n=928  overall Over 45.2%
      Over rate by move: down 2+ 43.2% (229) | down <2 39.8% (128) | no move 46.5% (202) | up <2 51.5% (132) | up 2+ 45.1% (237)
      FOLLOW THE MOVE (moved props): 52.6% of 726
      model pick when it AGREES with the move: 54.1% of 329 | DISAGREES: 48.6% of 397
    
    receiving_yards: n=2006  overall Over 46.3%
      Over rate by move: down 2+ 47.1% (412) | down <2 43.2% (250) | no move 47.8% (379) | up <2 51.2% (289) | up 2+ 43.9% (676)
      FOLLOW THE MOVE (moved props): 49.5% of 1627
      model pick when it AGREES with the move: 52.8% of 612 | DISAGREES: 52.5% of 1015
    
    receptions: n=1852  overall Over 46.0%
      Over rate by move: down 2+ 50.0% (2) | down <2 55.0% (131) | no move 46.1% (1510) | up <2 38.1% (202) | up 2+ 85.7% (7)
      FOLLOW THE MOVE (moved props): 41.8% of 342
      model pick when it AGREES with the move: 51.5% of 66 | DISAGREES: 60.5% of 276
    
    ALL stats: follow the move 49.6% of 3001; moves of 2+: 49.0% of 1824
    Read: following DK's line move is a coin flip overall (49.6%). Receptions: when the line went UP, Overs hit only 38.1% (202);
    one season, not checked elsewhere - not a rule.

## Dec 1 2026 - amendment 38 results
    2025 ESPN BET receptions: n=1917 overall Over 44.1%
      Over rate by move: down 2+ 0.0% (2) | down <2 52.3% (44) | no move 43.9% (1825) | up <2 41.9% (43) | up 2+ 66.7% (3)
      FADE THE MOVE: 53.3% of 92 | line UP -> Under 56.5% of 46 | line DOWN -> Over 50.0% of 46
      no-move props for comparison: Under 56.1% of 1825
    2026 DK receptions: n=1852 overall Over 46.0%
      Over rate by move: down 2+ 50.0% (2) | down <2 55.0% (131) | no move 46.1% (1510) | up <2 38.1% (202) | up 2+ 85.7% (7)
      FADE THE MOVE: 58.2% of 342 | line UP -> Under 60.3% of 209 | line DOWN -> Over 54.9% of 133
      no-move props for comparison: Under 53.9% of 1510
    Read: does NOT hold in 2025 - only 92 moved props, fade 53.3% vs 56.1% Under on unmoved props. No rule.

## Dec 1 2026 - Under picks by week and by model confidence (DK 2026 lines; information)
    DK prop lines 2026 by week (rush/rec yds/receptions/pass yds; week 12.5 = Nov 29 Sunday + SNF from the card log)
      week  1.0: n= 439  Overs hit 51.3% | model Under picks 47.8% of 268 | model Over picks 49.7% of 171
      week  2.0: n= 446  Overs hit 44.2% | model Under picks 55.9% of 304 | model Over picks 44.4% of 142
      week  3.0: n= 452  Overs hit 47.1% | model Under picks 55.6% of 324 | model Over picks 53.9% of 128
      week  4.0: n= 492  Overs hit 50.2% | model Under picks 53.5% of 355 | model Over picks 59.9% of 137
      week  5.0: n= 450  Overs hit 44.9% | model Under picks 53.4% of 313 | model Over picks 40.9% of 137
      week  6.0: n= 452  Overs hit 46.7% | model Under picks 55.0% of 307 | model Over picks 50.3% of 145
      week  7.0: n= 436  Overs hit 45.2% | model Under picks 57.0% of 330 | model Over picks 51.9% of 106
      week  8.0: n= 458  Overs hit 46.5% | model Under picks 55.4% of 343 | model Over picks 52.2% of 115
      week  9.0: n= 471  Overs hit 46.3% | model Under picks 55.5% of 330 | model Over picks 50.4% of 141
      week 10.0: n= 449  Overs hit 43.7% | model Under picks 55.6% of 304 | model Over picks 42.1% of 145
      week 11.0: n= 422  Overs hit 46.7% | model Under picks 56.2% of 283 | model Over picks 52.5% of 139
      week 12.0: n= 141  Overs hit 36.2% | model Under picks 60.6% of 104 | model Over picks 27.0% of  37
      week 12.5: n= 312  Overs hit 52.9% | model Under picks 51.1% of 219 | model Over picks 62.4% of  93
      weeks 1-6              Overs hit 47.4% of 2731; model Under picks 53.7%
      weeks 7-12 (thru Thu)  Overs hit 45.1% of 2377; model Under picks 56.2%
      last 3 (10-12.5)       Overs hit 46.0% of 1324; model Under picks 55.3%
    DK 2026 lines, model UNDER picks by how sure the model was (these top ones are what the parlay tool picks first)
      model said 50%-55%: Under hit 54.2% of  755  (model said 52.5%)
      model said 55%-60%: Under hit 55.4% of  793  (model said 57.5%)
      model said 60%-63%: Under hit 54.0% of  485  (model said 61.5%)
      model said 63%-66%: Under hit 58.4% of  399  (model said 64.3%)
      model said 66%-70%: Under hit 58.6% of  423  (model said 67.8%)
      model said 70%-100%: Under hit 53.0% of  602  (model said 76.4%)
    Read: Unders won every week but week 1 and Nov 29 Sunday; the model is OVERCONFIDENT on Unders - its 63-70% Unders hit ~58%,
    its 70%+ Unders 53%. The parlay tool ranks legs by that inflated chance, and the fair prices shown are too steep.

## Dec 1 2026 - amendment 39 results
    Amendment 39 - props chances recalibrated on DK 2026 lines: fit weeks 1-6, CHECK weeks 7-12
    
    rushing_yards: fit n=500, check n=428  (recal: a=-0.20, b=0.03)
      RAW      Brier 0.2807 | Under picks  78% | picks 49.3% | 55%+ picks 47.4% of  323 | 60%+ 44.0% of 209
      RECAL    Brier 0.2487 | Under picks 100% | picks 54.4% | 55%+ picks 51.6% of  289 | 60%+  nan% of 0
    
    receiving_yards: fit n=1065, check n=941  (recal: a=-0.09, b=0.05)
      RAW      Brier 0.2574 | Under picks  72% | picks 54.2% | 55%+ picks 53.8% of  640 | 60%+ 52.8% of 394
      RECAL    Brier 0.2480 | Under picks 100% | picks 55.3% | 55%+ picks  0.0% of    2 | 60%+  nan% of 0
    
    receptions: fit n=986, check n=866  (recal: a=-0.03, b=0.24)
      RAW      Brier 0.2490 | Under picks  73% | picks 56.8% | 55%+ picks 58.9% of  643 | 60%+ 61.2% of 459
      RECAL    Brier 0.2459 | Under picks  79% | picks 57.3% | 55%+ picks 56.9% of  144 | 60%+ 50.0% of 10
    
    passing_yards: fit n=180, check n=142  (recal: a=+0.08, b=-0.23)
      RAW      Brier 0.2699 | Under picks  35% | picks 48.6% | 55%+ picks 48.4% of   95 | 60%+ 41.7% of 48
      RECAL    Brier 0.2511 | Under picks  30% | picks 56.3% | 55%+ picks 53.8% of   13 | 60%+ 44.4% of 9
    
    ALL stats, weeks 7-12: chance the model gives the side it picks -> how often that side won
      RAW: 50%-55%: won 53% of 676 | 55%-60%: won 54% of 591 | 60%-65%: won 54% of 502 | 65%-70%: won 56% of 322 | 70%-101%: won 52% of 286
      RECAL: 50%-55%: won 57% of 1929 | 55%-60%: won 53% of 429 | 60%-65%: won 53% of 15 | 65%-70%: won 25% of 4
    Read: recalibration slope ~0.03-0.05 for rushing/receiving yards = the model's chance carries almost no information on DK
    lines beyond 'Unders win ~54%'; recalibrated it would pick Under 100%. Receptions is the exception (raw 60%+ picks 61.2% of 459
    in weeks 7-12). Passing yards: no information. Recalibration NOT applied.

## NFL 6-pt teaser leg on the game total (amendment 40, Dec 3; core/results/teaser_totals.txt). Needs 73.9% per leg.
2021-23 / 2024-26, closing total, pushes out. FAILS everywhere - the total is NOT a tested teaser leg.
- Card's total pick teased 6: 68.5% of 842 / 71.4% of 731. Edge 2+: 71.0% of 100 / 72.3% of 83.
- Card pick Over teased down 6: 66.9% / 74.0%. Over with edge 2+ (tonight's KC@LA case): 68.4% of 38 / 77.1% of 35 (too few, fails early).
- Card pick Under teased up 6: 70.3% / 68.8%. No model: every Over 64.8% / 71.1%, every Under 69.6% / 67.3%.
- Diagnostic, totals 41-46: card pick 67.5% / 68.8%. 2026 so far: card pick 67.9% of 168.
Note: includes playoff games (as balance.py did). Only the dog +1.5..+2.5 spread leg remains a tested teaser leg.

## NFL 3-team 6-pt teasers from rule T legs (amendment 41, Dec 3; core/results/teaser3.txt)
Same-week combos of dog +1.5..+2.5 legs, closing line, pushes out.
- 3-team: 47.4% of 116 (2011-17) / 47.7% of 373 (2018-26) / 49.2% of 242 (2024-26). Breaks even at +111 / +110 / +103.
- 2-team (comparison): 58.2% / 62.2% / 63.3%. Breaks even at -139 / -165 / -173.
- Weeks with 3+ legs: 37 of 147 / 72 of 185 / 29 of 56. Season by season swings widely (3-team 35-61% in full seasons).
Verdict rule: a 3-team teaser is a tested bet only if DK pays MORE than +111 (both periods). DK's price NOT checked by a tool.
Week 13 (Dec 3): only 2 legs on the card (LA +7.5 clean, PIT +8.5 NOT VERIFIED) - no 3-team teaser possible yet.

## Same-game combos (amendment 42, Dec 3; core/results/combos.txt). 2011-17 / 2018-26 / 2024-26, pushes out.
No pairing is linked: both-hit is within ~1-3 pts of the unrelated rate everywhere (noise), so same-game combos are
just two coin-flip-ish legs. dog + Under 25.5% / 26.0% / 22.5%; dog 1.5..2.5 + Under 26.4% / 25.6% / 22.7%;
fav + Over 24.8% / 23.1% / 26.3%; dog + Over 24.8% / 25.8% / 26.6%; fav + Under 24.9% / 25.1% / 24.7%.
Same-game teasers (dog 1.5..2.5 +6 with total 6): + Under 55.8% / 50.1% / 47.2%; + Over 48.2% / 51.6% / 54.9%.
Compare: 2-team teaser of two rule-T dogs in DIFFERENT games 58.2% / 62.2% / 63.3% (amendment 41).
Verdict: none passes in both periods at the 2-team -120 teaser bar (54.5%); dog + total teasers are weaker than dog + dog.

## Rule T dog teaser legs by total (amendment 43, Dec 3; core/results/teaser_lowtotal.txt). Needs 73.9%.
- total <= 44: 77.8% of 99 / 78.7% of 178 / 78.9% of 76 (2024-26) - "fails" only on count (99, one short of 100).
- total > 44: 75.6% of 131 / 76.0% of 225 / 78.2% of 87 - PASSES. All legs: 76.5% / 77.2% - PASSES.
- 2-team same-week, both legs: <= 44 65.6% of 32 / 71.2% of 111 / 77.0% of 61; > 44 52.9% of 70 / 61.7% of 133 / 60.0% of 60 (small counts).
- Diagnostic 40.5-44 (KC@LA 43.5): 79.7% / 78.9% / 80.4%. 48.5+: 66.0% / 72.2% / 82.9%.
Verdict: no change - both splits clear 73.9% per leg; low totals a little higher, not enough games to make it its own rule.

## Moneyline parlays of the card's winner picks (amendment 44, Dec 3; core/results/ml_parlays.txt)
Closing moneylines (nflverse, not DK), same-week combos. ROI per $1, 2011-17 / 2018-26 / 2024-26. ALL FAIL.
- All picks: singles -0.7% / -3.0% / -1.9%; 2-leg -2.4% / -6.0% / -3.4%; 3-leg -4.6% / -9.1% / -4.3%.
- Model chance 60%+: 2-leg +0.4% / -3.5% / +2.8%; 3-leg +1.9% / -4.4% / +5.9% (2018-26 loses).
- Model chance 70%+: 2-leg +1.6% / -3.4% / -12.9%; 3-leg +6.5% / -7.1% / -20.1%.
Parlaying picks that lose singly loses more. Winner picks hit ~67% (72-79% at 60%+/70%+), but the price already covers it.

## Defense matchups and totals (amendment 45, Dec 4; core/results/defense_totals.txt). Ranks known before kickoff.
TEST 1 (pass 52.4%+ both periods, 100+, p<.05) - ALL FAIL:
- Both defenses top 8 -> Under 50.0% of 106 / 51.7% of 149 / 59.6% of 47 (2024-26). Last-3 rank: 53.2% / 50.7% / 48.8%.
  Season AND last-3: 54.1% of 37 / 49.2% of 65. Top-8 D vs bottom-8 O -> Under 57.3% / 49.8% / 44.3%.
  Both defenses bottom 8 -> Over 37.3% / 48.5% / 51.4% (odd, not a pre-stated rule - not chased).
- Why: the closing total already prices the defenses. Both-top-8 games close at 43.5 on average and score 43.6;
  all games close 45.2 and score 45.7 (closing lines, nflverse).
TEST 2: main centered total 50.2% / 50.8% / 52.1%; defense-first total 48.7% / 49.1% / 52.1%; when they disagree,
defense-first right 48.5% of 820 / 48.6% of 1353 / 50.0% of 428. Verdict: defense-first does NOT replace the main total.
Neither total method beats the closing line - every NFL total pick stays a LEAN (near coin flip).

## Card NFL model vs OPENING lines (amendment 46 + 46b leak check, Dec 4; core/results/openers.txt)
Openers: 2024-25 ESPN BET, 2026 DraftKings (ESPN core odds API; closes match nflverse within 1 pt 98%).
- SPREAD, centered, all games: 54.3% of 396 (2024-25) / 64.9% of 168 (2026), p=0.009 - PASSES the amendment-46 rule.
  By season 59.3% / 49.0% / 64.9% (2025 lost). Bigger edges did NOT do better (edge 1+: 49.2% / 62.5%) - edge size is
  not informative. Line moved toward the pick 62% / 61% of the time.
  46b leak check (game-week QB news): no QB change/backup 55.0% / 64.5%; spread moved < 1.5 pts 54.1% / 65.6%; both
  56.9% / 60.8%. The QB/line-move leak does NOT explain it. NOT checked: injury inputs (game-week report) - still a
  possible leak. Status: PROMISING, NOT PROVEN - only 3 seasons, one losing; needs a live early-week log.
- TOTAL, centered: 52.9% of 401 / 57.1% of 168, p=0.216 - fails. Edge 2+: 61.9% of 42 / 69.6% of 23 (p=0.032, too few).

## Dec 3 TNF review - KC 17 @ LA 10 (total 27)
Card: teaser leg LA +7.5 WIN (KC by 7), winner KC WIN, spread LA +1.5 loss, total Over 43.5 loss.
Defense-first test: Under 43.5 WIN, LA +1.5 loss. Chris (after kickoff, not logged as a read): "2 top teams, not an
ordinary game" - right; it was not asked for before kickoff (rule 7d) - process miss.
Clean receptions props 5-2: Worthy O1.5 (3) W, Rice O3.5 (4) W, Gray O1.5 (2) W, E. Johnson O2.5 (3) W, Walker O2.5 (3) W,
Downs U3.5 (8) L, Kelce O3.5 (3) L. Parlays (cap skipped - Chris's call, not model record): P1 Over/LA+1.5/Worthy LOST,
P2 Downs U/Rice O LOST, P3 Gray O/E. Johnson O WON. One game - no model change from it (rule 7f).
Correction (Chris, Dec 4): grade by BET, not by leg. Tonight's bets: 3 parlays + 1 teaser = 1-3 (25%). The teaser LOST
(Rams +7.5 leg won, the second leg did not). I first reported the teaser leg as a "win" - misleading. From now on every
review leads with bets won/lost (and money when the slip is logged), legs second.
Dec 4: Chris declined early-week cards (injuries/non-starters unknown that far out). Opener result stays a finding only.

## Style vs style matchups (amendment 47 + 47b, Dec 4; core/results/style_tests.txt). Closing lines, pre-game style (last 16 games).
15 of 16 bet lines FAIL: pressure D vs pressure-weak O (46-51%), deep O vs leaky/stingy pass D (42-57%, flips by period),
run/pass mismatches (44-55%), man-heavy D vs man-beating O (47-54%), pace both fast -> Over (57.3% / 48.0%), both slow -> Under
(57.9% of 19 / 33.3%), favorite that keeps throwing when ahead -> favorite (51.3% / 47.5%).
PASSES: 6b favorite (3+) that SITS ON THE LEAD (pass rate over expected when up 8+ in Q3-4, bottom 25%) -> UNDERDOG spread:
57.8% of 192 / 57.5% of 318 / 53.3% of 105 (2024-26), p=0.010. 2024 lost (43%).
47b robustness: bottom 20% 56.8% / 58.7% PASSES; bottom 33% 54.8% / 55.1% (p=0.085); favorite 3-6.5 56.3% / 59.7% PASSES;
favorite 7+ 62.0% of 50 / 52.6% of 97; HOME favorite 61.5% / 58.7% PASSES; ROAD favorite 46.9% of 49 / 55.5% of 110 - fails early.
Status: FINDING (does not hold for road favorites 2011-17, so 47b's bar is not fully met; 1 of 16 lines could be luck).
Not on the card unless Chris decides.

## Dec 4 college championship Friday review (card core/cards/cfb_2026-12-04_ccg.txt; Chris passed - no bets)
Finals: JXST 20 @ LIB 17; LT 17 @ GASO 41; TTU 33 vs UTAH 34; SDSU 17 @ BOIS 28; NDSU 27 @ UNM 30.
Clean games (4): spreads 1-3 (all favorites; dogs covered 3 of 4), winners 3-1, totals 2-2. NDSU@UNM (NOT VERIFIED,
backup QBs): UNM -9.5 loss, winner win, Under 38.5 loss. Parlays (not bet): P1 Utah Under/Utah -1.5 LOST, P2 Liberty
Over/-11.5 LOST -> 0-2. Defense-first test: spreads 3-2 (all dogs/away), totals 1-4.

## Game script -> totals (amendment 48, Dec 5; core/results/script_totals.txt). Chris's Toledo read: ran the ball, killed the clock.
Favorite by 3+, its run rate when up 8+ in Q3-4 over its last 16 games. ALL 4 LINES FAIL:
College sits on lead -> Under 50.5% of 1000 / 50.4% of 700 / 50.3% of 575 (2024-26); keeps throwing -> Over 49.2% / 48.0% / 47.9%.
NFL sits on lead -> Under 55.9% of 202 / 44.3% of 323 / 45.8% of 107; keeps throwing -> Over 52.9% / 47.7% / 51.4%.
Robustness (20%/33% cutoffs, favorite 3-6.5 vs 7+) all fail. Toledo's 2026 lead-run percentile was 66% (not top 25%), so the
rule would not have flagged today's game. Reading: a team's PAST game-script habit is already in the closing total; what Chris
saw was in-game. His live reads are logged (log_entry.py live) and graded by scoreboard.py - that is where that read gets tested.

## How-teams-play matchup model, NO line in the model (amendment 49, Dec 5; core/results/matchup.txt). Chris chose "A".
Offense mix x (its run/pass EPA + defense's run/pass EPA allowed), big plays vs big plays allowed, success vs success allowed,
pace, game script, site; last 16 games; refit weekly on earlier games only. ALL 14 LINES FAIL:
| | College 2017-22 / 2023-26 / 2024-26 | NFL 2012-17 / 2018-26 / 2024-26 |
|---|---|---|
| Spread, all games | 48.8% / 50.5% / 50.3% (favorites 23%) | 50.4% / 49.9% / 46.7% (favorites 26%) |
| Spread, edge 4+ | 48.8% / 50.5% / 50.0% | 50.0% / 52.6% / 47.6% |
| Total, all games | 50.5% / 48.9% / 48.6% (Overs 65%) | 52.4% / 49.3% / 49.9% (Overs 54%) |
| Total, edge 4+ | 50.1% / 47.8% / 47.3% | 54.7% of 245 / 51.8% of 525 / 54.1% of 183 |
| Winner 3%+ value ROI | -1.2% / -11.9% / -11.7% | -6.6% / -8.2% / -11.8% |
Squared error vs the closing line: college margin 350.5 vs 238.7, total 301.5 vs 260.1; NFL margin 182.0 vs 166.1, total
187.7 vs 176.3. Biases: picks the underdog ~75% of the time; college totals 65-72% Overs. Raw (not schedule-adjusted) college
numbers mislead badly (FCS and weak schedules). Second line-free model to fail (amendment 12 was the first).

## Learning model of DK's mistakes (amendment 50, Dec 6; core/results/learner_nfl.txt, learner_cfb.txt). Chris: "a model that learns".
Target = result minus DK's closing number; inputs = each team's last 8 games as separate slots (no averages); LightGBM retrained
every week. Bet when it says DK is off by 3+. ALL 4 LINES FAIL:
| | Early | Recent | Last 3 |
|---|---|---|---|
| NFL spread 3+ | 48.3% of 389 (2012-17) | 49.8% of 630 (2018-26) | 55.7% of 140 |
| NFL total 3+ | 47.8% of 366 | 48.7% of 682 | 48.5% of 167 (Overs 62%) |
| College spread 3+ | 51.1% of 1530 (2017-22) | 49.5% of 311 (2023-26) | 51.2% of 213 |
| College total 3+ | 50.3% of 1716 | 51.3% of 390 | 51.1% of 270 (Overs 64%) |
No input carried more than ~2% of the model's weight - it found no pattern in past games that DK misses.
