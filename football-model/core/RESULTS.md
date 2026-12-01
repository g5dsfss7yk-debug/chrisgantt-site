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
