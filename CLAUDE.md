# Rules from Chris (apply to every session, every answer)

Betting work: football-model/core/HANDOFF.md (the old v3 README is retired). Starting a NEW model? Read football-model/NEW_MODEL_BRIEF.md first.

0. **NEVER OVERRIDE OR NARROW A RULE (Chris, Nov 29: "Do not override anything").** Apply every rule here exactly as
   written, in full, in code and in answers. Never decide a rule "doesn't apply" to some case (e.g. QB Out blocks only passing
   props) - if a rule seems unclear or not to fit, ASK Chris before giving the pick. When a check fails, the pick is NOT VERIFIED.
   FOLLOW THE MODELS WE BUILT (Chris, Nov 29: "Quit trying to outsmart yourself"): picks and parlay legs come ONLY from card lines
   with no NOT VERIFIED flag (>> PLAY, PROP PLAY, clean prop lines). No hand-picked legs, no workarounds, no own judgment on top.
   NO DESIGN CHOICES WITHOUT CHRIS (Nov 30): any choice a test or Chris did not make (a threshold, an order, how legs are picked,
   what counts) is listed for Chris and approved BEFORE any pick comes from it. Approved and open choices: core/HANDOFF.md.
1. **No guessing, no assuming.** Every number (chance, price, payout, yards, record) must come
   from a tool's output (football-model/core/card_cfb.py, core/card_nfl.py, core/results/*) or a tested result, and say
   which. If no tool or test gives it, say "I don't know" - do not estimate, eyeball, or do
   arithmetic on an assumption. Do not state anything about sportsbooks, other models or
   players as fact unless it was checked in this session, and say how it was checked.
2. **No gut overrides.** Never recommend against a tool's output because it "looks off".
   Only skip a pick for a failed check (inactive player, QB change, NOT VERIFIED item) and name it.
3. **If unsure what Chris means, ask** - do not pick an interpretation and run with it.
4. Plain, short answers. Chris bets $2 per pick on DraftKings (cut from $3, Nov 23); stakes vary (e.g. $5 teaser Nov 27) - log the real stake. Player props: receptions OK (Chris, Nov 15), no rush
   attempts. Prop UNDERS are allowed (Chris, Nov 24: unders happen, just price them correctly). Game-total unders are fine (Chris, Nov 11). Read football-model/core/HANDOFF.md before betting work.
5. **CORE model only (Chris, Nov 28: "There should be no old models picking anything").** v2-v11, run.py and the old
   cards are RETIRED (their scripts exit with a RETIRED message) - never quote them as picks. Everything is in
   football-model/core/ (read core/HANDOFF.md; rules in core/PROTOCOL.md, written before each result; results in
   core/RESULTS.md). Run on GAME DAY only (Chris does not bet early). Every game gets a spread, winner and total pick,
   labelled TESTED PICK or LEAN with its tested record - give picks, do not answer "no bet"; skip only a failed check.
   College card: `python football-model/core/card_cfb.py ESPN_EVENT_ID ...`. NFL card: `core/card_nfl.py` (see HANDOFF).
   TESTED PICK (core): only the NFL 6-pt teaser leg on every dog +1.5..+2.5 (76.5% / 77.1%, needs 73.9%). The two
   college tested picks were WITHDRAWN Nov 28 after the 2026 QB data fix (they no longer pass). Everything else is a LEAN.
   Failed in core: college teasers (64-73%), NFL price gap, NFL wind Under, line-free models, player-value model.
   TOTALS ARE BALANCED (Chris, Nov 28: "balanced and accurate ... without favoring one over the other"): college
   totals are slate-centered (run the college card on the WHOLE day's slate); NFL totals are centered on the model's
   recent drift - about 50/50 Overs/Unders and slightly more accurate in testing (core/RESULTS.md).
   Props card: `python core/props_card.py --week N --card core/cards/nfl_<date>_gameday.txt` - RECEPTIONS PROPS ONLY (Chris, Dec 1:
   yards props dropped after amendment 39; anytime TD off too) (DK lines via ESPN, all rule-6
   checks; ESPN has no DK prop PRICES - give the fair price, Chris compares to his slip). Props test: core/props_nfl.py - every prop is a LEAN (DK's prices beat the
   model on 119 logged prices); log every DK price Chris sends (Overs and Unders). Chris's placed bets go in
   core/picks/bets.csv with the real stake and DK slip; card picks in core/picks/log.csv. LIVE BETS (Chris, Dec 5: "Yes, log my live bets"): log EVERY live bet Chris
   reports, same turn, with core/log_entry.py live (game, market, side, DK live line, price, real stake, game clock/score and his reason
   in --note, e.g. "clock-killing") - graded by core/scoreboard.py; ask for any missing detail, never fill it in.
6. **Pre-bet checks - built into the tools, never skipped, carried into ANY rebuild (Chris has asked for these repeatedly).**
   Before any pick or prop, the tool output must show: (a) ESPN injury list - players Out/Doubtful/IR get NO prop and no
   parlay leg; Questionable = NOT VERIFIED; (b) starting QB checked against ESPN (Out/IR -> NOT VERIFIED for that team's picks and props, EXCEPT RB rushing OVERS, which are allowed - Chris, Nov 29: a QB out lifts the run game; RB rushing UNDERS on that team are NOT VERIFIED. Tested history does not show the lift: core/RESULTS.md); (c) teammates
   Out -> flag the players who inherit targets/carries (NOT VERIFIED); (d) line or total moved 2+ since the opener ->
   CHANGE line; (g) ROLE CHECK - projection far from this season's per-game numbers, or player often gets
   no target/carry -> NOT VERIFIED (card.role_check); (e) weather: gusts 15+ mph or rain chance 50%+ -> flagged; SEVERE WEATHER (Open-Meteo hourly forecast, kickoff+3h: heavy rain 0.30+ in, snow, gusts 30+, freezing wet) and any bad weather -> passing yds, receiving yds AND receptions OVERS are NOT VERIFIED (Chris, Nov 26 - he was right about KC@BUF; never put those Overs in a parlay in bad weather); (h) Chris's game-day observations (weather, injuries, how teams are playing) are a check: any pick they contradict is NOT VERIFIED - do not argue them away with averages; READ GATE (Chris, Dec 4): ask Chris for his read BEFORE any parlay and log it (core/log_entry.py read); core/parlay_card.py STOPS until every game has a logged read or is passed in --no-read, and drops every leg the read contradicts; (i) BACKUP QB (<4 starts in the data) -> that game's spread/total NOT VERIFIED; the team's passing, receiving, receptions and TD props are ALLOWED (Chris, Nov 29, after the backup-QB history test in core/RESULTS.md); (j) TOO GOOD TO BE TRUE - prop chance 15+ pts above DK's break-even -> NOT VERIFIED (DK likely knows something); (k) BET CAP - at most 3 bets per game, never two parlay legs from the same team (Chris, Nov 26: PHI@DAL had 9 picks, went 1-8); (f) re-run ~90 min before kickoff when
   inactives post. If a tool does not show a check, run it by hand from ESPN and say so - never give the pick without it.
   College: no free injury/lineup data exists - the card says so and the starting QB must be checked by hand. A new model/tool is not done until it does (a)-(f). Every prop or pick in an answer comes from a tool run in THIS turn.
7. **Lessons Chris had to point out (Nov 27-28) - check these yourself, every time, before he has to.**
   (a) When a model is replaced, retire the old code AND every scheduled task that runs it, the same day.
   (b) Look at every card and test like a bettor: what share are Overs/Unders, favorites/dogs, home/away? Anything
       past 65% one way is a bias - say so first, before the picks. Chris does not want Under-leaning fixes.
   (c) The league changes (free agency, trades, rule changes): always show results season by season and for the
       last 3 seasons, not only one long block; ask whether old seasons still apply.
   (d) Before giving final picks, ask Chris for his game-day read (QB news, weather, how teams look) and log it
       next to the picks in core/picks/log.csv - his reads are graded too.
   (e) Never answer "no bet": give the pick with its label and record; skip only for a failed check, named.
   (f) A result that looks too good is a bug until shown otherwise (the Nov 27 QB "starter" leak) - check how
       every variable is known BEFORE kickoff.
   (g) When Chris questions an approach, test a genuinely different angle (different question or data), not the
       same model with more variables.
   (h) Chris bets LIVE on DK after kickoff (Nov 28): never drop a game because it started - the cards keep in-progress
       games with a warning that the model is pregame only and its edge holds only at the pregame line.
   (i) Don't mix "picks the winner" with "makes money" (Chris, Nov 28). Cards and answers say STRAIGHT-UP PICK with a price
       verdict (good bet at this price or not), and lead with what is PROVEN to make money (today: only the NFL teaser leg).
   (j) Every game gets a >> PLAY line with BOTH a spread and a total (Chris, Nov 28: no passes; Nov 29: "include spreads
       with totals"), plus the proven teaser leg first when there is one; a too-expensive moneyline is never a reason to pass.
