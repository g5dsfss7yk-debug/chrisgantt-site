# core - ONE complete model (college first, then NFL). Written and committed BEFORE any result (Nov 27 2026)

Chris (Nov 27): "I believe this whole model to be broken... take the best of the models and build a new complete
model that does not track back constantly to the old models." Order: college first, then NFL. Scope: games + props.
Carry over: the ideas that passed tests + every pre-bet check, re-tested inside this model. Defense (Chris): takeaway
rate, pass rush, defensive TDs/big plays, and separate pass and run defense - "why would you leave out any variable".

Standalone: everything lives in `core/` (code) and `data/core/` (downloads). Nothing is imported from `v2`..`v11`,
`nflmodel`, `cfbmodel`. Rules follow NEW_MODEL_BRIEF.md: settings chosen on the EARLY period only, the LATE period
checked ONCE, then frozen; judged live only on games it never saw. No hand overrides. Anything added after results
goes in "Amendments" at the bottom, dated, and labelled as found after the fact.

## College - data
- Play-by-play 2014-2026: cfbfastR (sportsdataverse-data GitHub release `cfbfastR_cfb_pbp`), free, no API limit.
- Player stats per play 2014-2026: cfbfastR-data `player_stats` (for props).
- Lines: CollegeFootballData `/lines` (one call per season and season type; free plan, 740 calls left this month).
  Spread is the HOME number (-7 = home favored). History has no spread/total juice: graded at -110 (needs 52.4%).
- Live: ESPN scoreboard/summary - DraftKings spread, total, moneyline (pickcenter), venue, weather forecast.
- Audit first (`core/audit_cfb.py`): missing values by season, sign of spread vs result, duplicate games.

## College - team ratings (walk-forward: a game uses only games played before its week)
Plays used: scrimmage plays (rush or pass, sacks included) while the offense's win chance is 5%-95% (garbage time out).
Every stat is measured on the offense's plays in that game, so each team gets an OFFENSE number (what it does) and
a DEFENSE number (what it lets offenses do / makes offenses do):
| stat | per | why |
|---|---|---|
| pass EPA | dropback | pass offense / pass defense (separate - Chris) |
| rush EPA | rush | run offense / run defense (separate - Chris) |
| success rate | play | consistency |
| turnovers | game | offense giveaways / DEFENSE TAKEAWAY RATE (Chris) |
| sack rate | dropback | PASS RUSH (Chris). Pressures are not in free college data - not available. |
| explosive plays (20+ yds) | play | BIG PLAYS allowed (Chris) |
| return TDs (INT/fumble returned for TD) | game | DEFENSIVE TDs (Chris) |
| plays | game | pace (totals) |
Opponent adjustment: for each stat, ridge regression stat ~ offense team + defense team + home (penalty 5), each game
weighted 0.5^(games ago / H) counting back from the week being predicted, last two seasons only. FCS teams are rated
like any team. The ONLY tuned setting: H in {4, 8, 16} games, chosen on EARLY-period error (below).

## College - game model
For each game, matchup terms per stat s: home expected = home OFF_s + away DEF_s; away expected = away OFF_s + home DEF_s.
- MARGIN (home points minus away): OLS on [closing spread, neutral-site flag, and (home expected - away expected) for
  every stat]. TOTAL: OLS on [closing total, and (home expected + away expected) for every stat].
- All 8 stats go in (Chris: no variable left out). No variable selection; weights are printed.
- Walk-forward: season S is predicted from a fit on 2015..S-1 (2014 is rating warm-up). EARLY 2017-2022, LATE 2023-2026.
- Choosing H: the H with the lowest EARLY mean squared error of margin + total; then LATE is run once with that H.
- Winner: chance = normal(predicted margin, residual SD from the fit); value vs DK moneyline where history has one.

## College - bets and pass rule (fixed now)
Lines: EARLY = median of listed books' closing line; LATE = DraftKings closing line only (games without one are not bets).
Bet types: spread all games / edge 2+ / edge 4+; total all games / edge 2+ / edge 4+ (edge = |model - line| pts);
winner where the model chance beats the DK moneyline's break-even by 3+ pts.
- TESTED PICK: both periods >= 52.4% at -110 (winner: positive ROI at the listed moneyline), combined one-sided
  binomial p < 0.05 against 52.4%, 100+ bets in each period. Else LEAN. Every game still gets all three picks.
- Carry-over re-tested here: "college spread edge 2+ vs the game-day line" (old v2 result 55.2% / 54.3%) is the
  edge 2+ test above. Weather Under, teasers and price gap were NFL tests - for college they are NOT tested picks.
- Known bias check (old flaw: total leans were mostly Overs): the share of Over picks is printed for each period.

## College - props (after the game model)
Stats: passing yards, rushing yards, receiving yards, receptions, anytime TD. Projection = player's exponentially
weighted per-game average (same H) x the opponent defense factor for that stat type (pass EPA / rush EPA rating,
fit on EARLY). Chance of Over/Under from the spread of (actual / projection) seen in EARLY, by stat.
Test (no DK college prop history exists - so NOT tested against DK): calibration on LATE - predicted vs actual hit
rate in 10 bins, worst gap <= 5 pts = "calibrated", else "NOT calibrated". Every college prop is a LEAN.

## College - checks the card prints (CLAUDE.md rule 6), never skipped
(a) Injuries: ESPN has NO college injury lists (checked Nov 27: 0 of 25 games) -> every pick/prop prints
    "no college injury list - check by hand" and props are NOT VERIFIED until Chris confirms the player is playing.
(b) QB: starter = most pass attempts in the team's last game; if he differs from the team's main QB this season ->
    QB CHANGE, NOT VERIFIED. (i) BACKUP QB: fewer than 4 starts in the data -> spread/total and passing props NOT VERIFIED.
(c) Teammates: a receiver or RB who missed the team's last game (no stats) -> teammates' props flagged.
(d) Line or total moved 2+ since the opener -> CHANGE. (e) Weather (ESPN forecast, outdoor only): gusts 15+ or rain
    chance 50%+ -> flagged; bad weather -> passing yds, receiving yds, receptions OVERS NOT VERIFIED.
(f) Re-run ~90 min before kickoff. (g) Role check: projection far from this season's per-game numbers -> NOT VERIFIED.
(j) Prop chance 15+ pts above DK break-even -> NOT VERIFIED. (k) Max 3 bets per game, no two parlay legs from one team.
Log: `core/picks/log.csv` (every printed pick). Scoreboard: `core/scoreboard.py` (live record next to tested record).

## NFL (second) - written into this file before any NFL result, same structure
NFL protocol is added here as an amendment BEFORE any NFL result, with the same rules (all defense variables,
early/late periods, freeze, checks a-k).

## Amendments
1. (Nov 27, BEFORE any result - implementation details, nothing run yet.) (a) "Games ago" for the rating weights =
   weekly slates ago (one slate per regular-season week; all bowls/playoffs = one slate per season). (b) Fumble-return
   TDs are flagged neither pass nor rush in cfbfastR and only 8% are flagged turnover (audit, 2023): they are counted as
   offense plays, as turnovers and as return TDs. (c) Winner p-value = one-sided t-test that the mean profit per $1
   bet is above 0 (both periods combined). (d) The game fit uses the median closing line in every season (more games);
   bets in LATE are still graded only at the DraftKings line. (e) cfbfastR 2026 play-by-play currently ends at week 12;
   the live card prints the last week its ratings include.
2. (Nov 27, Chris: "this model isn't just based on defense" -> add everything else. Written BEFORE any result with
   these variables. NOTE: LATE 2023-26 was already looked at once (amendment-free run above), so a pass here is
   weaker evidence than a first look; the live scoreboard is the clean test.)
   Added to the college game model, on top of the 8 stats (H stays 4, chosen on EARLY):
   - QB (play-by-play passer names, 2014+): starter = most dropbacks for the team in that game. qb_value = his
     dropback EPA in all EARLIER games, shrunk: sum / (dropbacks + 200). backup_qb = 1 if fewer than 4 earlier starts.
     qb_change = 1 if the starter differs from the team's previous game.
   - Elo: CFBD pregame Elo for each team (in the play-by-play).
   - Talent: CFBD team talent composite for the season (missing - mostly FCS - = that season's lowest value).
   - Returning production: CFBD percent of last season's PPA returning, faded out by week 6:
     value x max(0, 1 - (week - 1) / 5) (missing = season mean).
   - Rest: days since the team's previous game, capped at 14.
   - Travel: miles (/1000) from the team's home stadium to the game venue (CFBD venues + team locations).
   Every variable enters MARGIN as home minus away and TOTAL as home plus away. Nothing is selected or dropped.
   Weather: history is not available today (Open-Meteo archive rate-limited; CFBD weather is a paid feature) - it is
   added later in its own amendment, before its result. Injuries: no free college data - not possible.
   Same bets, same pass rule, results printed next to the first run (8 stats only) on the same games.
3. (Nov 27, BEFORE any amendment-2 result - fill rules found in the data check.) CFBD pregame Elo is complete for
   FBS-vs-FBS games but missing for ~85-99% of games with an FCS team. Missing Elo = the team's most recent earlier
   Elo; if none, the lowest Elo seen that season. Talent starts in 2015 (2014 is warm-up only). Rest: first game of a
   season = 14. Travel: team or venue without coordinates = 0. QB with no earlier dropbacks: qb_value 0, backup_qb 1.
4. (Nov 27, BEFORE any amendment-2 result.) CFBD percent-returning has impossible values (UMass 2021 -3.1, New Mexico
   State 2021 1.7: ratios to a near-zero 2020 total). Clipped to 0..1 before the fade. Travel extremes checked: real
   overseas games (Stanford-Rice and Cal-Hawai'i in Sydney). Talent is missing for the 2014 warm-up season only.
5. (Nov 27, FOUND AFTER the amendment-2 result.) Leak: "starter = most dropbacks in that game" uses in-game
   information (a starter hurt early is recorded as a backup start, which the closing line did not know). The
   amendment-2 TESTED PICK labels are withdrawn until re-run. Fix: starter = the QB on the team's FIRST dropback of the
   game (known at kickoff). Everything else unchanged. The re-run decides; both runs stay in RESULTS.md.
6. (Nov 27, NFL - written BEFORE any NFL result. Chris: "Build the NFL model next".)
   Data (nflverse GitHub releases, free): schedules (scores, closing spread/total with juice, moneylines, roof, temp,
   wind, rest, division), play-by-play 2006-2026, injury reports 2009-2026, depth charts 2009-2026, weekly player stats.
   Own copies in data/core/nfl/. Lines in history are nflverse closing lines (not DraftKings - no DK history exists);
   graded at the listed juice where present, else -110. Live: ESPN DraftKings line, injuries, weather.
   NOTE: every NFL season has already been used by the old builds (v3-v11 used 2006-26) - there is no unseen NFL
   period. Rules are fixed here anyway; the live scoreboard is the only clean test.
   Periods: ratings warm up 2006-08; game-model fit from 2009 (first injury season); EARLY 2011-2017, LATE 2018-2026.
   Same 8 opponent-adjusted stats as college (pass EPA/dropback, rush EPA/rush, success, turnovers incl. fumbles lost
   and interceptions, sack rate, explosive 20+ yd plays, defensive return TDs, plays), win chance 5-95%, ridge
   penalty 5, last two seasons, H in {4, 8, 16} chosen on EARLY error.
   Plus: QB (first-dropback starter; qb_value = earlier dropback EPA / (n + 200); backup < 4 earlier starts; change
   vs previous game); INJURIES: starters = rank-1 players on the team's depth chart from its PREVIOUS week (2025-26
   format: latest snapshot 6+ days before kickoff); counts of offensive non-QB starters and defensive starters listed
   Out/Doubtful (or IR) on that week's injury report, and counts listed Questionable; rest days (nflverse, cap 14);
   division game; weather (outdoor/open only, game book): wind over 10 mph, degrees below 40 F, rain/snow in the
   weather text, dome flag. Margin = home minus away; total = home plus away. Nothing selected or dropped.
   Elo: not in nflverse - not used (the 8-stat ratings are the team strength). Travel: not used (no free stadium
   coordinates without the rate-limited geocoder) - stated, not hidden.
   Bets and pass rule: same as college (spread/total all, edge 2+, edge 4+; winner 3%+ value; 52.4% both periods,
   p < 0.05, 100+ bets each). Bias check: share of Over picks printed.
   Carry-over tested rules re-tested here with the same data, no model: (T) 6-pt teaser leg on every dog +1.5..+2.5
   (needs 73.9% per leg); (P) price gap - moneyline-implied margin 1+ pt off the spread, take the spread side the
   moneyline favors; (W) total Under when game-book wind is 15+ mph or the weather text has rain/snow. Pass = 52.4%
   (T: 73.9%) both periods, p < 0.05, 100+ each.
   Card checks a-k (CLAUDE.md rule 6) from ESPN on game day; props come after the game model, own amendment.
7. (Nov 27, BEFORE any NFL result - found in the NFL audit, core/results/audit_nfl.txt.)
   (a) nflverse schedules have NO weather text column -> rain/snow cannot be built; dropped from the model and rule W
       becomes "game-book wind 15+ mph" only. Stated, not hidden.
   (b) Game-book wind/temp are missing for many outdoor games (2022 46%, 2023 21%, 2026 76%). A missing value is NOT
       read as calm: wind/cold terms = 0 AND a wx_missing flag (1 per outdoor game without data) enters the total
       model; rule W skips those games. Live: ESPN forecast gust fills wind (gusts run higher than game-book
       sustained wind - that mapping is not tested; the card says so).
   (c) Defensive return TD = return_touchdown on a pass or rush play scored by the defense (td_team = defteam);
       kick/punt return TDs (470 of 1910 flagged) are special teams and not counted.
   (d) Turnovers = interceptions + fumbles lost on the offense's plays.
8. (Nov 27, BEFORE any NFL result.) (a) Game-level variables (wind, cold, wx_missing, dome) go only in the TOTAL
   model; division game goes in both; neutral site in margin. (b) Price-gap rule P converts the no-vig moneyline to
   an implied margin with SD = std(margin - closing spread) over 2006-2010 (before every test period). (c) Games
   not yet played have no QB/injury values from history; the live card fills them from ESPN (listed starter, injury
   report), never from the history defaults.
9. (Nov 27, NFL PROPS - written BEFORE any props result. Chris: "Build the props models". College props follow in
   their own amendment.)
   Stats: passing yards (starting QB = first dropback), rushing yards (RB, QB), receiving yards and receptions (WR, TE,
   RB), anytime TD (rush or receiving TD; RB, WR, TE). No rush attempts (Chris). Data: nflverse weekly stats + snap
   counts 2013-2026 - a player-game counts if he had 1+ offensive snap (so 0-catch games are included, not dropped).
   Eligible: 3+ earlier games in the last two seasons.
   Base = player's exponentially weighted mean of that stat over earlier games (last two seasons), half-life HP in
   {4, 8, 16} games - the only tuned setting, chosen on EARLY log loss.
   Adjustments (all in, nothing selected): actual = base x (b0 + b1 opponent factor + b2 team-total ratio + b3 key
   receivers out + b4 lead RB out + b5 player Questionable + b6 backup QB + b7 wind over 10 + b8 cold below 40 +
   b9 wx_missing + b10 dome). Opponent factor = opponent's weighted stat allowed to that position group / league - 1.
   Team-total ratio = closing implied team total / league average - 1. Key receivers = team's top-2 by earlier target
   share, lead RB = most earlier carries (Out/Doubtful on the injury report, player himself excluded).
   Fit by least squares on EARLY 2014-2019 only, frozen, applied to LATE 2020-2026.
   Chance Over/Under = empirical distribution of actual / prediction in EARLY, by stat and prediction tercile.
   Anytime TD: logistic regression on log(base TD rate + 0.01) and the same adjustments, EARLY only.
   Test (no DK prop history before Nov 2026): test line = the player's mean of his last 8 earlier games rounded to
   x.5 (TD: 0.5). Per stat, LATE: "calibrated" if in 10 bins of predicted chance (bins with 100+ props) actual hit
   rate is within 5 pts of predicted; "beats naive" if Brier score is lower than the naive chance (EARLY share of
   Overs at that same kind of line) in BOTH periods. Every prop stays LEAN (not tested against DK).
   DK check (forward, the only DK test possible): on v8/prices/dk_props.csv graded rows logged before kickoff
   (165 now), Brier of this model vs DK's break-even chance - printed, not a pass (too few; old rule waited for 300).
   Card checks a-k on every prop (ESPN injuries, QB, teammates out, role check, weather, too good to be true, bet cap).
10. (Nov 27, FOUND AFTER the props result - bug.) The test line (last-8 mean rounded down to x.5) can be -0.5 or 0.5
    yards for players with almost no touches (backup QBs, fullbacks); with a near-zero projection the ratio method
    breaks (rushing: predicted 97%, actual 47% in that bin). DraftKings never offers such props. Fix: test lines below
    the smallest line DK offered for that stat in Chris's logged prices are excluded (rushing 1.5, receiving 3.5,
    receptions 1.5; passing and TD unchanged - none affected). The card applies the same floor (no prop priced below
    it). Both runs are kept in RESULTS.md.
11. (Nov 27 ~6:05 PM CT, Chris: "test college teaser legs before the Utah game". Written BEFORE any result.)
    College 6-point teaser legs, no model, spreads only. Four rules, nothing else tried:
    C1 every underdog +6; C2 every favorite +6 (e.g. -10.5 -> -4.5); C3 dogs +1.5..+2.5 (the NFL rule);
    C4 favorites -7.5..-8.5 (teased through 7 and 3). EARLY 2017-22 at the median closing line, LATE 2023-26 at
    DraftKings only; pushes out; pick'em games out. Break-even: 73.9% per leg (2-team, -120; DK's college teaser
    price is not checked by any tool - Chris reads it on the slip). Pass = 73.9%+ both periods, one-sided binomial
    p < 0.05 against 73.9% (both periods together), 100+ legs each. Also printed (information, not a rule): C1/C2
    split by spread size (under 7 / 7-14 / over 14).
12. (Nov 28, Chris: "These model fail will happen all the time if you keep basing of DK lines" -> "yes build the
    line-free version". Written BEFORE any result.)
    LINE-FREE game models, college and NFL: identical to the all-variables models (college: amendments 2-5, leak-free
    QB; NFL: amendments 6-8) but with NO betting line anywhere in the model - no closing spread, total or moneyline
    as an input. The model makes its own margin and total; only the bets are graded against the line (that is what
    pays). Rating memory H in {4, 8, 16} re-chosen on EARLY squared error of the line-free model.
    Bets: spread and total at edge 0+ / 2+ / 4+ / 7+ (7+ added because a line-free model disagrees with the line by
    more); winner where the model chance beats the moneyline break-even by 3+ pts. Same periods, lines and pass rule
    as before (52.4% both periods, p < 0.05, 100+ each). LATE periods were seen before (college once, NFL by every
    old build) - a pass is weaker evidence; the live scoreboard is the clean test. Results printed next to the
    with-line model on the same games.
13. (Nov 28, Chris: "C" = better player data. Written BEFORE any result.) NFL only (college has no injury data).
    Replace "how many starters are out" with "how much value is out". Player value = exponentially weighted per-game
    average over his EARLIER games (last two seasons, half-life 8 games), nflverse weekly stats 2012+:
      offense (RB/WR/TE/FB): receiving EPA + rushing EPA per game;
      defense (DL/LB/DB): sacks + 0.5 QB hits + interceptions + 0.5 passes defended + 0.5 tackles for loss + forced
      fumbles per game (weights fixed here, not fitted);
      offensive line: no individual stats exist - count of depth-chart OL starters out (previous week's chart).
    Team-game variables: off_val_out / def_val_out = sum of values of the team's players listed Out or Doubtful that
    week (matched by player id); off_val_q / def_val_q = same for Questionable; ol_out. QB stays as before.
    Added to the all-variables NFL model (with the line - the most accurate one) as home-minus-away (margin) and
    home-plus-away (total). Because player stats start in 2012: fit from 2013, EARLY 2014-2017, LATE 2018-2026, and the
    model WITHOUT the player values is re-run on exactly the same seasons for the comparison. Same bets (edge 0/2/4/7)
    and pass rule. Also printed: the same with no line (amendment 12). PFR pressure data starts 2018 - not used.
14. (Nov 28, Chris: "fix the over bias in the totals". Written BEFORE any result.) Tested Over shares: college
    65-79%, NFL 56-66%. Two fixes for the TOTAL model only (spreads unchanged), college and NFL with-line
    all-variables models (college H=4 first-dropback QB; NFL H=4):
      M (median): fit the total by median (50th percentile) regression instead of least squares - the pick then
         compares the TYPICAL total to the line, not the average (totals have a long high tail).
      O (offset): the line's weight is fixed at 1 and the model predicts only (total - line) from the other inputs.
    Original (least squares) printed beside. Choice between M and O: higher EARLY all-games total hit rate; LATE run
    once with it. Bias counts as fixed if the LATE Over share is 40-60%. Same bets (edge 0/2/4) and pass rule; a
    total is a TESTED PICK only under the usual rule. The card uses the chosen fix from then on.
15. (Nov 28, Chris's choice after amendment 14: "I don't like the unders, old models picked them a lot and did not
    cover".) NFL totals stay on the ORIGINAL least-squares model (Over share 62%; 49.3% / 50.4%), not the median fix
    (37% Overs on 2018-26; 50.6% / 51.3%). College totals: median fix (50% Overs) unless Chris says otherwise.
16. (Nov 28, Chris: "An 8 year gap from 2018 to 2026... the league has changed a lot... I do not think comparing those
    gaps are reasonable" -> "yes test recent seasons only". Written BEFORE any result.)
    RECENT-ONLY fit: the model weights for season S are fit on seasons S-3..S-1 only (3 seasons, Chris's number - not
    tuned). Everything else as now: NFL with-line all-variables model (H=4; totals original least squares, Chris's
    choice); college with-line all-variables model (H=4, first-dropback QB; totals median, amendment 14).
    Judged on recent seasons only, two periods: NFL 2021-2023 / 2024-2026; college 2020-2022 (median line) /
    2023-2026 (DraftKings). Compared with the current all-seasons fit on exactly the same games. Bets: spread and
    total edge 0/2/4, winner 3%+ value; pass = 52.4%+ both periods, p < 0.05, 100+ each. Season-by-season printed.
17. (Nov 28, AFTER the amendment-16 result - card wiring only.) College card: totals come from the last-3-season,
    median total model; a total 2+ points off the DK line is labelled TESTED PICK with its record (53.1% / 57.2%);
    under 2 points stays LEAN. College spreads and winners stay on the all-seasons fit (recent-only did not improve
    them). NFL stays all-seasons for everything.
18. (Nov 28, Chris: "Maybe you need to look at it in different ways" -> "try 1 and 2". Written BEFORE any result.
    Era evidence checked first from plays/points per game only, no betting results: college FBS plays/game fell from
    179.7 (2022) to 175.6 (2023) and stayed lower, totals and points fell with it -> college era starts 2023.
    NFL has no single clean break (points 43.8 in 2022 after 46.0 in 2021; plays drift down 2024-25) -> NFL era
    starts 2022 (first season of the lower-scoring run).)
    APPROACH 1 - follow the changes (base = the current card models: college margin all-seasons, college total
    last-3 median; NFL all-seasons least squares):
      1a ERA FIT: weights for season S fit only on seasons of the same era before S; if there is none yet, last 3.
      1b IN-SEASON RECALIBRATION: margin and total predictions get + (sum of this model's errors on games earlier
         in the SAME season) / (games + 100), so the model adjusts within weeks when the game changes.
    APPROACH 2 - predict the bet result directly: gradient-boosted trees (sklearn HistGradientBoosting, settings
      fixed now: depth 3, learning rate 0.05, 200 rounds, min 50 games per leaf) trained on "home covered?" and
      "Over hit?" (pushes out) from every model input plus the line. Variants: trained on all earlier seasons, or
      on the last 3 seasons. Bet the side with chance >= 53%, 55%, 58% (three fixed thresholds).
    Judged on the recent periods: NFL 2021-23 / 2024-26; college 2020-22 / 2023-26 (DK). Pass = 52.4%+ both
    periods, p < 0.05, 100+ bets each. Over share printed. Compared with the current card models on the same games.
19. (Nov 28, AFTER the amendment-18 result - card wiring only.) College card spreads: in-season recalibration (1b)
    on the all-seasons margin model; a spread 2+ points off the DK line is labelled TESTED PICK (56.3% / 54.7%,
    with the multiple-testing caution printed). Totals unchanged (amendment 17). NFL unchanged.
20. (Nov 28 ~11 PM CT, Chris: "you are averaging instead of seeing how a team changes from year to year, especially
    in CFB where the transfer portal has drastically changed CFB in the last 2 years". Written BEFORE any result.)
    Evidence checked first (team strength only, no betting results): correlation of a team's season EPA margin with
    the previous season fell from 0.49-0.60 (2017-2023, most years) to 0.40 / 0.45 / 0.39 (2024 / 2025 / 2026).
    Also found AFTER earlier results (stated, not used to choose anything): the college total model is above the DK
    line on 66-67% of games from week 9 on in 2025-26 while Overs hit 48-49%; Saturday Nov 28's card had 87% Overs.
    TEST - portal-era ratings: in the college ratings, games from the PREVIOUS season are multiplied by k
    (k = 1 current, 0.5, 0.25). Everything else as the current card (H = 4; margin all-seasons fit + in-season
    recalibration; total last-3 median). k chosen on 2024 (all-games spread + total squared error), then 2025-2026
    checked ONCE. Bets: spread/total all games and edge 2+, Over share printed. The card switches to the chosen k
    only if it beats k = 1 on 2025-26 on BOTH spread and total all-games hit rate. Rating window stays two seasons.
21. (Nov 28, bug fix - Chris: "fix the QB data bug".) cfbfastR's 2026 play-by-play had passer names on 1% of pass
    plays (new play-text format "#18 A.Snelsire pass ..."). core/data.py now fills missing passers from cfbfastR's
    player file (full names) matched on game, team, quarter, clock, down, distance, yard line when under half are
    named: 2026 -> 85% named, 88% of team-game starters. 2026 QB inputs (value, starts, backup, change) were wrong
    before this fix in the card and in the 2026 part of every test; the tested college rules get re-checked with it.
22. (Nov 28, Chris: "make this model make a balanced and accurate choice on an over or an under without favoring
    one over the other". Written BEFORE any result.) CENTERED TOTALS: the total edge becomes
    (model total - line) - median of (model total - line) over the previous N games (games before this one's week),
    N = 400 college / 100 NFL (about two to three weeks of games) - removes the model's recent drift, so Overs and
    Unders come only from games that stand out against it. Base totals unchanged: college last-3-season median model,
    NFL original least squares. Judged on the recent periods (college 2020-22 / 2023-26 DK; NFL 2021-23 / 2024-26):
    total edge 0 / 2 / 4 with the centered edge, Over share and hit rate, season by season, and weeks 1-8 vs 9+.
    Counts as FIXED only if the Over share is 40-60% in both periods AND weeks 9+ AND the all-games hit rate is not
    lower than the current version's in either period. If it is fixed, the cards switch to it; a centered total
    2+ points off is a TESTED PICK only under the usual pass rule. Chris's Nov 28 instruction replaces amendment 15
    (he now wants balance in both leagues, not an Over lean).
23. (Nov 28, AFTER results.) (a) Amendment 21 re-check with corrected 2026 QB data: college spread 2+ recalibrated
    56.3% / 53.8% (p=0.088) and college total 2+ last-3 median 53.1% / 53.9% (p=0.148) NO LONGER PASS -> both
    TESTED labels withdrawn; every college pick is a LEAN. (b) Amendment 22 centered totals FIXED the lean in both
    leagues by the rule -> both cards use centered totals from now on (replaces amendment 15's NFL Over-leaning
    choice, per Chris's Nov 28 instruction). Centered college median N = 400 games of this season (DK totals); NFL
    N = 100. The only core TESTED PICK left: NFL 6-pt teaser leg on dogs +1.5..+2.5.
24. (Nov 28 ~11 AM CT, written BEFORE any result.) Found live: with amendment 22 the Nov 28 early college slate was
    still 87% Overs (season drift only +0.6). SLATE-CENTERED totals: edge = (model - line) - median(model - line)
    over all games of the SAME week (known before kickoff: model and lines). Balanced on every card by design.
    Same periods, bets and comparison as amendment 22 (vs current raw and vs amendment-22 centered). Replaces
    amendment 22 on the cards only if Over share is 40-60% in both periods and weeks 9+ AND its all-games hit rate
    is not lower than amendment 22's in either period.
25. (Nov 28, AFTER the amendment-24 result.) College card: totals SLATE-CENTERED (won by the rule: 51.8% / 51.7%,
    49% / 50% Overs). NFL card: stays on amendment-22 centering (slate version lost: 49.8% / 50.7%). The college card
    must be run on the whole day's slate (the median is taken over the games in the run).
26. (Nov 28, Chris: "fix the home team bias in spreads". Written BEFORE any result.) Live: the Nov 28 college card
    picked home teams on 72% of spreads; tests showed home shares up to 73-89% (college 2023-26). Two CENTERED
    SPREAD versions, spread edge = model margin - margin implied by the line:
      R rolling: edge - median(edge) over the previous N games before this week (N = 400 college, 100 NFL);
      S slate:   edge - median(edge) over all games of the same week (known before kickoff).
    Base margins unchanged (college: all-seasons fit + in-season recalibration; NFL: all-seasons fit). Judged on
    college 2020-22 (median line) / 2023-26 (DK) and NFL 2021-23 / 2024-26: spread edge 0 / 2 / 4, home share and hit
    rate, weeks 9+, season by season. A version qualifies if home share is 40-60% in both periods and weeks 9+ AND its
    all-games hit rate is not lower than the current version's in either period. If both qualify, the higher combined
    all-games hit rate wins; if none qualifies, the card keeps the current spreads and says so. Winner rows stay LEAN
    unless they pass the usual rule.
27. (Nov 28, AFTER the amendment-26 result.) NFL card: spreads ROLLING-centered (qualified: 50.8% / 52.9%, home 51% /
    50%). College: no version qualified (balanced but 2023-26 hit 52.7% / 51.9% vs current 53.3%) - card keeps the
    current spreads, home lean shown by the bias check; Chris to decide whether to trade that for balance.
28. (Nov 28, Chris: "defense has to be considered a variable" -> "Lets do both". Written BEFORE any live pick.)
    (1) DEFENSE PANEL on every card (college and NFL): each team's opponent-adjusted defense from the card's own
        ratings, ranked (1 = best): pass defense (pass EPA allowed), run defense (rush EPA allowed), pass rush (sack
        rate forced), takeaways, big plays allowed, success rate allowed; plus MISMATCH flags: a top-25% pass rush vs
        an offense in the worst 25% for sacks taken; top-25% takeaways vs worst-25% giveaways; top-25% run defense vs
        worst-25% run offense (college ranks among FBS teams).
    (2) DEFENSE-FIRST model, a LIVE test (Chris's view, weights set by judgment - NOT fitted, NOT tuned on results):
        defense composite = mean of the z-scores of those six defensive ratings, re-scaled so 1 = one standard
        deviation. Margin = DK line margin + 3.0 pts x (home composite - away composite).
        Total = DK total - 2.0 pts x (home composite + away composite) (better defenses -> lower total).
        Picks: the side/total the defense-first number favors; edge = distance from the DK line. Logged as
        df_spread / df_total, label "DEFENSE-FIRST live test". No backtest record (by Chris's choice it is judged
        on real games): after 100+ graded picks per league its record is compared with the main card on the same
        games. The 3.0 / 2.0 weights are not changed before that comparison unless Chris asks.
29. (Nov 28 ~4 PM CT, Chris: "yes balance the college spreads" - his decision over the amendment-26 rule, which
    kept the current spreads.) College card spreads: ROLLING-centered (amendment-26 tie-break: higher combined hit,
    51.9% / 52.7%, home 47% / 48%; slate version 51.8% / 51.9%). Center = median of (model margin - line margin) over
    the last 400 games of this season (DK lines), with the current in-season recalibration.
30. (Nov 28, Chris: "add last 3 games defense to the panel". Display only - no pick changes.) The defense panel adds
    each defense's LAST 3 GAMES this season (raw per-game numbers, NOT opponent-adjusted): pass EPA allowed, rush EPA
    allowed, sack rate forced, takeaways per game, big plays allowed; ranked among the same teams, a last-3 composite
    rank, and a TREND tag when the last-3 composite rank is far from the season composite rank (college 25+ ranks,
    NFL 6+): IMPROVING / SLIPPING. The defense-first model still uses the season ratings (amendment 28 unchanged).
31. (Nov 28 night, Chris: "test it" - betting every model winner. Written BEFORE any result.) Today's card winners
    went 34-8, +$10.26 on $84 at DK moneylines. TEST: $1 on the model's winner (chance > 50%) in EVERY game at the
    moneyline (college: median listed ML 2020-22, DraftKings ML 2023-26; NFL: nflverse closing ML 2021-23 / 2024-26),
    using the card's margin model (college: all-seasons fit + in-season recalibration; NFL: all-seasons fit) and its
    normal win chance. Also split (information): heavy favorites (-300 or shorter), -299 to +100, underdogs; and only
    when the model chance beats the moneyline break-even (value 0+ and 3+ pts). Season by season ROI. Pass = positive
    ROI in BOTH periods, one-sided t-test p < 0.05 on profit per $1, 100+ bets each period. Else LEAN.

32. (Nov 30, Chris: "Do B and C". Written BEFORE any result.)
    B: an NFL card total with |centered edge| < 0.5 is labelled COIN FLIP and is never a parlay leg (display + parlay rule,
       no model change).
    C: test of the props model's Under lean against DK, on Chris's logged DK prop prices (v8/prices/dk_props.csv, logged
       before kickoff, graded; matched by core/props_nfl.dk_check, HP=4 fit on 2014-19). For each prop: the model's side
       (Over if model chance > 50%) and DK's no-vig chance. Report: share of Unders the model picks vs DK's lean; hit rate of
       the model's Overs and Unders; hit rate when the model is MORE Under than DK by 5+ pts and MORE Over by 5+ pts; Brier
       model vs DK. Information only (too few props for pass/fail); no model change unless Chris decides after seeing it.
    (Nov 30, Chris: "Add the coin flip rule to the college card too") B also applies to the college card's slate-centered totals.
33. (Dec 1 ~7:30 PM CT, Chris: "review the under picks, the model seems ... back to leaning towards unders". Written BEFORE
    the result.) Finding that prompted it: on 312 graded DK lines (Nov 29 + SNF) the props model said Over 43% on average,
    Overs hit 53%; it picked Under 70% of the time. Test: SLATE-CENTERED props (same idea as college totals, amendment 24):
    for each day's slate and stat, shift every model Over chance by (0.5 - median model Over chance on that slate's DK lines);
    uses no results, so no leak. Compare raw vs centered on (1) the 312 Nov 29/SNF DK lines and (2) the 86 DK-priced props
    of Nov 25-27 (dk_check): Over/Under share, hit rate of picks, hit rate of picks 55%+, Brier. Information for Chris; the
    card changes only if Chris decides.
34. (Dec 1, Chris: "Fit 23-24 and check 25-26. Only players DK actually post props for" + "Both, side by side". Written
    BEFORE any result.) ESPN keeps no DK yardage/reception prop lists for 2023-2025 (checked: 2023 = DK first/last TD lists
    only; 2024-25 = none). Two stand-ins, run side by side, same props model form as core/props_nfl.py:
    A) ESPN BET list: fit on 2024 player-games that had an ESPN BET prop for that stat (ESPN BET's list starts in 2024,
       so the fit is 2024 only).
    B) Today's DK list: fit on 2023-24 player-games of players DK posted that prop for in 2026.
    CURRENT) the card's model (2014-19 fit, all players) for comparison.
    Checked (never fitted) on REAL lines: 2025 ESPN BET lines and 2026 DK lines (weeks 1-12, games in the data).
    Per season: model Over % vs actual Over %, share of Under picks, pick hit rate, picks 55%+, Brier. Information for
    Chris; the card changes only if Chris decides.
35. (Dec 1, MNF, Chris: "I still have a feeling averages play into it" - all 3 MNF parlays lost on Unders. Written BEFORE
    the result. DIAGNOSTIC only, no model change.) On DK's 2026 lines (weeks 1-12, core/props_recent.py lists), current props
    model: split its UNDER picks by the player's LAST-3-GAMES average vs DK's line (last-3 above the line = recent form says
    Over while the longer average says Under). Report Under-pick hit rate for last-3 above vs at/below the line, per stat, and
    the same for Over picks. If Unders lose when last-3 is above the line, the long average is the problem Chris suspects.
36. (Dec 1, Chris: "Weighted is another word for average" -> "All three side by side". Written BEFORE any result.
    DIAGNOSTIC only - no picks come from these until Chris approves a rule.) Three non-average angles on DK's 2026 lines
    (weeks 1-12, core/props_recent.py lists), each reported as the Over hit rate per group vs the overall Over rate:
    (1) CLEAR COUNT: in his last N games played (N = 4, 6, 8 shown side by side), how many went over THIS DK line.
        Signal Over if more than half, Under if fewer than half. Hit rate of the signal per N, and Over rate by count.
    (2) ROLE NOW: his LAST game only - snap % (snap counts), target share (rec yds/receptions/pass: targets / team targets),
        carry share (rushing). Over rate by third of last-game share (thirds cut on these DK rows), and Over rate when the
        last-game share rose vs fell from the game before (two single games, no average).
    (3) MATCHUP: opponent defenders on that week's injury report as Out/Doubtful who played 50%+ of defensive snaps in their
        last game. Receiving/receptions/passing count CB, S, LB; rushing counts DE, DT, NT, LB (incl. OLB/ILB/MLB).
        Over rate for 0, 1, 2+ such defenders out.
37. (Dec 1, Chris: "yes test the line moves". Written BEFORE any result. DIAGNOSTIC - no picks change unless Chris decides.)
    DK 2026 prop lines (weeks 1-12) re-pulled from ESPN with DK's OPENING line and its last line (current). Move = last - open.
    Groups: down 2+, down under 2, no move, up under 2, up 2+ (2 = the CHANGE threshold already in rule 6d). Report per stat:
    Over rate per group; hit rate of FOLLOW THE MOVE (Over if the line went up, Under if it went down, moved props only);
    and the current props model's pick hit rate when its side AGREES vs DISAGREES with the move.
38. (Dec 1, Chris: "run the receptions check on last season's lines". Written BEFORE any result.) Out-of-season check of the
    amendment-37 receptions finding (DK 2026: line went UP -> Over 38.1% of 202; FADE the move 58.2% of 342). Same test on
    2025 ESPN BET receptions lines (open -> last, re-pulled from ESPN): Over rate by move group, and FADE THE MOVE hit rate
    (Under if the line went up, Over if it went down). Caveat known before running: amendment-34 Overs hit only ~35-44% on
    2025 ESPN BET lines, so its line data may be off. It "holds" only if fading the move beats the no-move Over/Under split
    in 2025 too; still LEAN, and no card change unless Chris decides.
39. (Dec 1, Chris: "yes run that test" - reset the props chances to what happened on DK's lines. Written BEFORE any result.)
    Method (Claude's choice, listed for Chris): per stat, a 2-number logistic recalibration of the current model's Over
    chance (outcome ~ logit(model chance)), FITTED on DK 2026 lines weeks 1-6, CHECKED on weeks 7-12 (never fitted).
    Report on weeks 7-12, raw vs recalibrated: chance buckets (said vs hit), Brier, share of Under picks, pick hit rate,
    picks 55%+ (count and hit rate). Card changes only if Chris decides.
40. (Dec 3 ~6:00 PM CT, Chris: "You picked the over why not tease it with that?". Written BEFORE any result.)
    NFL 6-point teaser leg on the GAME TOTAL. Pass = 73.9% per leg (2-team, -120, same as rule T) in BOTH periods,
    100+ legs each, pushes out. Periods 2021-23 / 2024-26 (same as the centered-total test, amendment 22), plus
    season by season (rule 7c). Graded at the nflverse closing total.
    (A) The card's total pick (CENTERED edge, OLS, previous-100-game median, exactly balance.py), teased 6 points
        its way (Over L -> Over L-6, Under L -> Under L+6). Also by centered edge 2+ (tonight's Over is edge 2.6).
    (B) No model: every Over teased 6, every Under teased 6.
    Diagnostic only (Claude's choice, not a pass rule): totals 41-46 (tonight's 43.5 sits there).
    Card changes only if Chris decides.
42. (Dec 3 ~6:05 PM CT, Chris: "Test 1 too, dog + under combos". Written BEFORE any result.)
    Same-game 2-leg combos, NFL regular+playoff games, closing spread and total, periods 2011-17 / 2018-26, last 3
    seasons 2024-26, and season by season (rule 7c). A combo with a pushed leg is left out.
    Combos: (1) dog + Under, every dog; (2) dog + Under, dogs +1.5..+2.5 (rule T games); (3) favorite + Over (mirror);
    (4) dog + Over and (5) favorite + Under (the other two pairings, for comparison);
    (6) same-game TEASER: dog +1.5..+2.5 teased 6 + Under teased 6; (7) dog +1.5..+2.5 teased 6 + Over teased 6 (tonight's
    Rams +7.5 / Over 37.5 idea).
    Report: both-hit rate, the rate if the legs were unrelated (product of each leg's rate) and the lift, and the price the
    combo breaks even at (American odds). DK's same-game prices are NOT assumed - Chris reads them on the slip.
    Verdict: a combo is worth betting only at a DK price above its break-even in BOTH periods. Card changes only if Chris decides.
43. (Dec 3 ~6:10 PM CT, Chris: "Test 2 too, dog teaser with low totals". Written BEFORE any result.)
    Rule T legs (NFL dog +1.5..+2.5 at the closing line, teased 6), split by closing total <= 44 vs > 44 (44 = the
    cut the retired v2 dig used; not re-chosen). Periods 2011-17 / 2018-26 as rule T, last 3 seasons 2024-26, season by
    season. Pass = 73.9% per leg both periods, 100+ each, pushes out. Also: 2-team same-week combos with both legs <= 44.
    Diagnostic only (not a pass rule): total bands <=40, 40.5-44, 44.5-48, 48.5+.
    If <= 44 passes and > 44 fails, Chris decides whether the card's teaser leg changes. Card changes only if Chris decides.
44. (Dec 3 ~6:15 PM CT, Chris: "No 4 but do 5" - moneyline parlays of the card's winner picks. Written BEFORE any result.)
    Picks = the card's STRAIGHT-UP PICK (walk-forward model, H from nfl_test.json, side with model chance > 50%), priced at
    the nflverse closing moneyline. Parlays = every 2-leg and every 3-leg combination of picks in the SAME week; payout =
    product of the legs' decimal odds; a tied game drops the combo. Periods EARLY 2011-17 / LATE 2018-26 + last 3 seasons
    2024-26 + season by season. Report hit rate and ROI per $1. Singles shown for reference.
    Subsets (Claude's choice, listed for Chris): model chance 60%+ and 70%+ on every leg.
    Verdict: ROI > 0 in BOTH periods with 100+ combos each. Combos share games, so no p-value is claimed. DK's own parlay
    prices are NOT assumed. Card changes only if Chris decides.
45. (Dec 4, Chris: "Top 8, run both tests" - after "this is not an ordinary game, these are 2 top teams". Written BEFORE any result.)
    Defense ranks known BEFORE kickoff: for every NFL week, the card's own ratings (cfb.ratings_for_slate, H from
    nfl_test.json, games before that week only) -> defense.build composite rank among all teams (1 = best; = the card's
    season defense rank). Also the card's last-3-games defense rank (defense.last3, games before that week; teams with
    3+ games this season only). Graded at the nflverse closing total, pushes out. Periods 2011-17 / 2018-26, last 3
    seasons 2024-26, season by season. Pass for any total rule = 52.4%+ both periods, 100+ each, p < 0.05 (as rule T/P/W).
    TEST 1 - MATCHUP: games where BOTH defenses are top 8 (season rank). Under hit rate (and Over = 1 - Under). Also shown
    (Claude's choices, listed for Chris): both top 8 by last-3 rank; both top 8 by season AND last-3; both defenses bottom 8;
    one top-8 defense vs an offense in the bottom 8 (offense composite = mean z of the same six ratings on offense, sign so
    higher = better offense: pass EPA, rush EPA, success, big plays, fewer sacks taken, fewer giveaways).
    TEST 2 - DEFENSE-FIRST vs MAIN TOTAL on the same games: defense-first total pick (amendment 28: line - 2.0 x (home
    composite + away composite); Under when the two defenses' composites sum above 0) vs the card's main CENTERED total
    pick (balance.py / amendment 22). Report each one's hit rate, Over/Under share, and the record when they DISAGREE.
    Verdict rule (Chris decides): defense-first REPLACES the main total on the card only if it hits higher than main in
    BOTH periods AND 52.4%+ in both. Otherwise no card change unless Chris says so.
46. (Dec 4, Chris: "Do all three, test 1 now" - is the edge at the OPENING line? Written BEFORE any result.)
    Openers from ESPN's core odds API: 2024-25 = ESPN BET (provider 58; ESPN has no DK history for those seasons),
    2026 = DraftKings (provider 100). Regular season, games with an opening spread and total.
    Model = the card's NFL model (walk-forward fit on earlier seasons, closing-line rows, H from nfl_test.json), but at
    prediction the line inputs are the OPENERS (that is what is known when the opener is bet). Pick = side of the model vs
    the opener; CENTERED as the card (edge minus median of model-minus-opener over the previous 100 games); raw shown too.
    Graded vs the OPENER (pushes out). Also: the same picks graded vs the CLOSE, and how often the line moved toward the
    pick (opener -> close).
    Known limit: the model's injury/QB/weather inputs are game-week values, more than is known when lines open.
    Pass = 52.4%+ in 2024-25 AND in 2026, 100+ each, p < 0.05 combined - spreads and totals separately; edge 1+/2+ shown.
    If it passes, Chris decides whether to bet earlier. No card change from this test.
    46b. (Rule 7f check, written BEFORE running it, after the spread edge-0+ "PASSES" looked too good: 2026 64.9%, while
    edge 1+/2+ did worse.) Suspected leak: game-week QB/injury inputs that were NOT known at the open. Same picks, vs the
    opener, centered edge 0+, on (a) games with no QB change and no backup QB on either team, (b) games whose spread moved
    less than 1.5 pts open->close (little news), (c) both (a) and (b). If the hit rate falls to ~50% there, the pass is
    the leak, not an edge, and test 46 is recorded as NOT shown.
47. (Dec 4, Chris: "Run all 6" - how teams PLAY, style vs style, not averages. Written BEFORE any result.)
    Data: full nflverse play-by-play 2010-26 (pass_oe, air_yards, score, clock) + nflverse participation 2016-25 (pass rushers,
    pressure, man/zone; no 2026 file exists). Style numbers per team = its LAST 16 GAMES BEFORE this game (crosses seasons;
    needs 8+), raw (not opponent-adjusted). Neutral plays = win prob 0.2-0.8, quarters 1-3, pass or rush. Top/bottom 25% =
    percentile among all teams as of that week (Claude's choice, listed for Chris). Graded vs nflverse CLOSING spread/total,
    pushes out. If both teams in a game flag with opposite spread bets, the game's spread bet is skipped.
    1 PRESSURE: defense pressure rate with 4 or fewer rushers top 25% AND opponent offense EPA per pressured dropback bottom
      25% -> that defense's team spread; total Under. Periods 2016-20 / 2021-25, last 3 = 2023-25.
    2 DEEP: (a) offense 20+ air-yard throw rate top 25% vs defense 20+ yd pass plays allowed top 25% (worst) -> offense spread,
      Over. (b) same offense vs defense big pass plays allowed bottom 25% (best) -> defense's team spread, Under.
    3 RUN/PASS MISMATCH: (a) run-heavy offense (pass rate over expected bottom 25%) vs defense rush EPA allowed top 25% (worst)
      and pass EPA allowed bottom 50% -> offense spread, Over. (b) pass-heavy offense (top 25%) vs defense pass EPA allowed top
      25% and rush EPA allowed bottom 50% -> offense spread, Over.
    4 COVERAGE: defense man-coverage rate top 25% vs offense EPA per dropback against man top 25% -> offense spread, Over.
      Periods: first season with man/zone data through 2021 / 2022-25.
    5 PACE: (a) both offenses' neutral pace (median seconds between snaps, same drive) in the fastest 25% -> Over.
      (b) both in the slowest 25% AND both pass rate over expected bottom 50% -> Under.
    6 GAME SCRIPT (favorites by 3+): (a) favorite's pass rate over expected when LEADING by 8+ in quarters 3-4 top 25%
      (keeps throwing) -> favorite spread; (b) bottom 25% (sits on the lead) -> underdog spread.
    Tests 2, 3, 5, 6: periods 2011-17 / 2018-26, last 3 = 2024-26.
    PASS = 52.4%+ in BOTH periods, 100+ bets each, p < 0.05 combined, AND 52.4%+ in the last 3 seasons (extra bar because
    ~18 bet lines are tested at once - about 1 could pass p < 0.05 by luck). Season by season shown. Card changes only if Chris decides.
    47b. (Written BEFORE running, after 6b passed - 1 of 16 lines, could be luck.) Robustness of 6b only, no new bet rule chosen
    from it: (i) cutoff bottom 20% and bottom 33% instead of 25%; (ii) favorite by 3-6.5 vs 7+; (iii) home vs road favorite;
    (iv) leak check: lead_proe uses only games before the week; nflverse pass_oe comes from nflverse's expected-pass model
    (fitted by nflverse on many seasons) - a model input, not a result. 6b stays a finding unless it holds in (i)-(iii) in
    both periods; Chris decides any card use.
48. (Dec 5, Chris on Toledo@Buffalo: "Toledo kept running the ball and killing the clock" - a team that sits on a lead kills
    the total. Written BEFORE any result.) GAME SCRIPT -> TOTALS, the totals version of 47 test 6 (same definitions, no new
    thresholds): favorite by 3+ at the closing line; its LEAD RUN RATE = run share of its run+pass plays (sacks = pass) when
    LEADING by 8+ in quarters 3-4, over its last 16 games before this game (crosses seasons; needs 8+ games and 20+ such plays);
    percentile among all teams with a value as of that week.
    (a) favorite SITS ON THE LEAD (lead run rate top 25%) -> UNDER. (b) favorite KEEPS THROWING (bottom 25%) -> OVER.
    College: raw run share (the college play-by-play has no expected-pass model - Claude's choice, listed). Lines and periods as
      the college protocol: EARLY 2017-22 median closing total, LATE 2023-26 DraftKings closing total; last 3 = 2024-26.
    NFL: 1 - pass rate over expected (nflverse pass_oe), exactly 47's 6b number; closing total; periods 2011-17 / 2018-26,
      last 3 = 2024-26.
    PASS = 52.4%+ both periods, 100+ bets each, p < 0.05 combined, AND 52.4%+ last 3 seasons. Season by season shown, plus the
    Over/Under share (the two lines are opposite sides on purpose - no Under-only fix). Robustness printed, not used to pass:
    cutoff 20% / 33%, favorite 3-6.5 vs 7+. Leak check: only games before this one feed the rate. Card changes only if Chris decides.
49. (Dec 5, Chris chose "A": "get off the averages ... pick from your models, not DK's". Written BEFORE any result.)
    HOW-TEAMS-PLAY MATCHUP MODEL, NO DK LINE ANYWHERE IN THE MODEL. DK's line is used only afterwards, to choose the side to bet.
    Each team's points vs this opponent come from how THIS offense plays meeting how THIS defense defends (last 16 games before
    the game, crossing seasons, 8+ games; raw, no opponent adjustment):
      1 MIX-MATCHED EFFICIENCY = offense's neutral pass rate x (its EPA per dropback + defense's EPA per dropback allowed)
        + (1 - pass rate) x (its EPA per run + defense's EPA per run allowed). Neutral = win prob 0.2-0.8, quarters 1-3.
      2 BIG PLAYS = offense's 20+ yd play rate + defense's 20+ yd plays allowed rate.
      3 STAYING ON SCHEDULE = offense's success rate (EPA > 0) + defense's success rate allowed.
      4 PACE = offense's plays per game + defense's plays faced per game.
      5 GAME SCRIPT = offense's pass rate when leading by 8+ in Q3-4 (missing -> that week's mean of all teams).
      6 SITE = home 1 / neutral 0 / away -1.
    Team points = least squares on 1-6, REFIT EVERY WEEK on all earlier games only (scores only, no line, no centering - scoring
    drift is followed by the weekly refit, not by DK). Spread = home pts - away pts; total = sum; winner chance = normal on the
    margin with the residual sd of the fit.
    Bets vs the closing line (college EARLY 2017-22 median close / LATE 2023-26 DK close; NFL 2012-17 / 2018-26 nflverse close),
    last 3 = 2024-26: spread and total at edge 0+ / 2+ / 4+; winner where the model chance beats the moneyline break-even by 3+.
    PASS = 52.4%+ both periods, 100+ each, p < 0.05 combined, AND 52.4%+ last 3 seasons (winner: positive ROI all three).
    Season by season shown; Over / favorite / home shares shown (rule 7b). Compared with the core card's model on the same games.
    Leak check: features and fit use only games before the week; the line never enters the model.
    CLAUDE'S CHOICES, listed for Chris before any pick: the 6 inputs; last 16 games; weekly refit; least squares; missing game
    script -> week mean; success = EPA > 0; 20+ yd = big play. 47's choices reused: neutral definition, 16-game window.
    No card change unless it passes and Chris decides.
50. (Dec 6, Chris: "innovation and a model that learns" - approved defaults, "include NFL". Written BEFORE any result.)
    LEARNING MODEL OF DK'S MISTAKES. Target = what DK's closing number got wrong: spread target = home margin + home closing
    spread (> 0 home covered); total target = final total - closing total. NOT a score prediction.
    Inputs, NO averages: each team's LAST 8 GAMES before this one, each game kept as its own slot (1 = most recent): points for,
    points against, margin vs that game's closing spread, total vs that game's closing total, site, offense EPA/play, success
    rate, big-play (20+ yd) rate, plays (pace), neutral pass rate, run rate when leading by 8+ in Q3-4, defense EPA/play,
    success and big-play rate allowed. Plus this game's closing spread, closing total and neutral site. Teams need 8 prior
    games (crosses seasons).
    Learner: gradient-boosted trees (LightGBM 4.x; fixed settings: 300 trees, learning rate 0.03, 15 leaves, 50+ games per
    leaf, 50% of inputs and 80% of games sampled per tree, seed 1). RETRAINED EVERY WEEK on all earlier weeks only.
    Bet when the predicted DK miss is 3+ pts: spread -> the side it says DK under-rated; total -> Over if + , Under if -.
    Lines: NFL nflverse closing (2010+ inputs), test 2012-17 / 2018-26, last 3 = 2024-26. College closing = DK where it
    exists, else median of books, for inputs and training; graded EARLY 2017-22 median close / LATE 2023-26 DK close;
    last 3 = 2024-26.
    PASS = 52.4%+ both periods, 100+ bets each, p < 0.05 combined, AND 52.4%+ last 3 seasons. Season by season; Over/Under,
    favorite/dog, home/away shares (rule 7b); edge 0+ shown for reference only. Top inputs printed. Leak check: every input
    is from games before this one; training only on earlier weeks. A pass is a bug until shown otherwise (rule 7f) - if
    anything passes, re-run with the order of games inside each week shuffled and with the current game's line removed.
    CHOICES: Chris approved the defaults (trees, last 8 games, weekly retrain, 3+ pts, both leagues). Claude's choices,
    listed: the per-game inputs above, the tree settings, 8 prior games required, DK-else-median for college inputs.
