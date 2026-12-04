"""Amendment 47 (Chris, Dec 4: "Run all 6"): style-vs-style matchup tests, graded vs the closing spread/total.
python core/style_data.py (once) ; python core/style_tests.py -> core/results/style_tests.txt
Style numbers = each team's last 16 games BEFORE the week (needs 8+), raw; percentiles among all teams as of that week."""
import os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import data, nfl
from cfb import pval

D = os.path.join(data.DATA, 'nfl')
pbp = pd.concat([pd.read_parquet(os.path.join(D, f'style_pbp_{y}.parquet')) for y in range(2010, 2027)], ignore_index=True)
part = pd.concat([pd.read_parquet(os.path.join(D, f'style_part_{y}.parquet')) for y in range(2016, 2026)], ignore_index=True)
part = part.rename(columns={'nflverse_game_id': 'game_id'}).drop_duplicates(['game_id', 'play_id'])
p = pbp[((pbp['pass'] == 1) | (pbp.rush == 1)) & (pbp.two_point_attempt != 1) & pbp.posteam.notna() & pbp.epa.notna()].copy()
p = p.merge(part, on=['game_id', 'play_id'], how='left')
p = p.sort_values(['game_id', 'play_id'])
neutral = p.wp.between(0.2, 0.8) & (p.qtr <= 3)
db = p.qb_dropback == 1; dr = (p.rush == 1) & ~db
gap = p.groupby(['game_id', 'fixed_drive']).game_seconds_remaining.shift() - p.game_seconds_remaining
p['pace'] = gap.where(neutral & gap.between(1, 60))
p['proe_n'] = p.pass_oe.where(neutral)
p['lead_proe'] = p.pass_oe.where((p.score_differential >= 8) & p.qtr.isin([3, 4]))
p['att_ay'] = p.air_yards.notna() & (p['pass'] == 1)
p['deep'] = (p.air_yards >= 20) & p.att_ay
p['db'] = db; p['dr'] = dr
p['exp'] = db & (p.yards_gained >= 20)
p['pe'] = p.epa.where(db); p['re'] = p.epa.where(dr)
r4 = db & (p.number_of_pass_rushers <= 4) & p.was_pressure.notna()
p['r4'] = r4; p['r4p'] = r4 & (p.was_pressure == 1)
p['prs'] = db & (p.was_pressure == 1); p['prs_e'] = p.epa.where(p.prs)
mz = db & p.defense_man_zone_type.notna()
p['mz'] = mz; p['man'] = mz & (p.defense_man_zone_type == 'MAN_COVERAGE'); p['man_e'] = p.epa.where(p.man)

agg = dict(season=('season', 'first'), week=('week', 'first'))
O = p.groupby(['game_id', 'posteam']).agg(**agg, proe_s=('proe_n', 'sum'), proe_c=('proe_n', 'count'), lp_s=('lead_proe', 'sum'),
                                          lp_c=('lead_proe', 'count'), deep=('deep', 'sum'), att=('att_ay', 'sum'), pace=('pace', 'median'),
                                          prs_e=('prs_e', 'sum'), prs=('prs', 'sum'), man_e=('man_e', 'sum'), man_o=('man', 'sum')).reset_index().rename(columns={'posteam': 'team'})
Dd = p.groupby(['game_id', 'defteam']).agg(**agg, db=('db', 'sum'), exp=('exp', 'sum'), pe=('pe', 'sum'), dr=('dr', 'sum'), re=('re', 'sum'),
                                           r4=('r4', 'sum'), r4p=('r4p', 'sum'), mz=('mz', 'sum'), man=('man', 'sum')).reset_index().rename(columns={'defteam': 'team'})
T = O.merge(Dd.drop(columns=['season', 'week']), on=['game_id', 'team'], how='inner')     # every team-game has both sides
sl = T[['season', 'week']].drop_duplicates().sort_values(['season', 'week']).reset_index(drop=True); sl['slate'] = range(len(sl))
T = T.merge(sl, on=['season', 'week']).sort_values(['team', 'slate'])
SUMS = ['proe_s', 'proe_c', 'lp_s', 'lp_c', 'deep', 'att', 'prs_e', 'prs', 'man_e', 'man_o', 'db', 'exp', 'pe', 'dr', 're', 'r4', 'r4p', 'mz', 'man']
roll = T.groupby('team')[SUMS].transform(lambda s: s.fillna(0).rolling(16, min_periods=8).sum())
roll['pace'] = T.groupby('team').pace.transform(lambda s: s.rolling(16, min_periods=8).mean())
roll['n'] = T.groupby('team').slate.transform(lambda s: s.rolling(16, min_periods=1).count())
roll[['team', 'slate']] = T[['team', 'slate']]
M = pd.DataFrame({'team': roll.team, 'slate': roll.slate, 'n': roll.n,
                  'proe': roll.proe_s / roll.proe_c.where(roll.proe_c > 0), 'lead_proe': roll.lp_s / roll.lp_c.where(roll.lp_c >= 20),
                  'deep': roll.deep / roll.att.where(roll.att > 0), 'pace': roll.pace,
                  'prs_epa': roll.prs_e / roll.prs.where(roll.prs >= 30), 'man_epa': roll.man_e / roll.man_o.where(roll.man_o >= 30),
                  'exp_allow': roll.exp / roll.db.where(roll.db > 0), 'pass_allow': roll.pe / roll.db.where(roll.db > 0),
                  'rush_allow': roll.re / roll.dr.where(roll.dr > 0), 'press4': roll.r4p / roll.r4.where(roll.r4 >= 50),
                  'man_rate': roll.man / roll.mz.where(roll.mz >= 50)})
M = M[M.n >= 8]
STY = ['proe', 'lead_proe', 'deep', 'pace', 'prs_epa', 'man_epa', 'exp_allow', 'pass_allow', 'rush_allow', 'press4', 'man_rate']
# value known before slate i = each team's latest value from slates < i; percentile among all teams at that slate
rows = []
teams = sorted(M.team.unique())
for i in sl.slate:
    prev = M[M.slate < i].sort_values('slate').groupby('team').tail(1)
    prev = prev[prev.slate >= i - 40]                                   # team still active (about 2 seasons)
    if len(prev) < 20:
        continue
    pct = prev[STY].rank(pct=True)
    pct.columns = [c + '_p' for c in STY]
    rows.append(pd.concat([prev[['team']].assign(slate=i), prev[STY], pct], axis=1))
PRE = pd.concat(rows, ignore_index=True).merge(sl, on='slate')

g = nfl.schedule()
g = g[g.season.between(2011, 2026) & g.result.notna() & g.spread_line.notna() & g.total_line.notna()][
    ['game_id', 'season', 'week', 'home_team', 'away_team', 'result', 'total', 'spread_line', 'total_line']]
for s, c in (('h', 'home_team'), ('a', 'away_team')):
    g = g.merge(PRE.drop(columns='slate').rename(columns={k: f'{s}_{k}' for k in PRE.columns if k not in ('season', 'week', 'slate')}),
                left_on=['season', 'week', c], right_on=['season', 'week', f'{s}_team'], how='left')
g['rs_home'] = g.result - g.spread_line                     # > 0 home covers
g['rt'] = g.total - g.total_line                            # > 0 Over
P_PBP = ((2011, 2017), (2018, 2026), (2024, 2026))
P_PRS = ((2016, 2020), (2021, 2025), (2023, 2025))
mzs = p[p.mz].groupby('season').size()
first_mz = int(min(s for s in range(2016, 2026) if mzs.get(s, 0) > 5000))
P_COV = ((first_mz, 2021), (2022, 2025), (2023, 2025))


def side_flags(fn):
    """fn(off, dfn) -> bool Series: flag for the OFFENSE side o vs defense d. Returns per game: home flagged, away flagged."""
    return fn('h', 'a').fillna(False).astype(bool), fn('a', 'h').fillna(False).astype(bool)


def spread_bets(home_flag, away_flag):
    """bet on the flagged side; both flagged -> skip. Returns signed spread outcome (> 0 win)."""
    m = home_flag ^ away_flag
    return g.rs_home.where(home_flag, -g.rs_home)[m]


txt = ['Amendment 47 - style vs style matchups (pre-game style, last 16 games; closing lines; pushes out).',
       'PASS = 52.4%+ both periods, 100+ each, p < 0.05, AND 52.4%+ last 3 seasons.', f'(coverage data from {first_mz})']


def report(lab, res, P):
    res = res[res != 0]
    out = []
    for a, b in P:
        x = res[g.loc[res.index, 'season'].between(a, b)]
        out.append((int((x > 0).sum()), len(x)))
    pv = pval(out[0][0] + out[1][0], out[0][1] + out[1][1])
    ok = all(n >= 100 and w / n >= .524 for w, n in out[:2]) and pv < .05 and out[2][1] and out[2][0] / out[2][1] >= .524
    by = ' | '.join(f"{y} {(res[g.loc[res.index, 'season'] == y] > 0).mean():.0%}/{int((g.loc[res.index, 'season'] == y).sum())}"
                    for y in range(P[0][0], P[1][1] + 1) if (g.loc[res.index, 'season'] == y).any())
    txt.append(f"  {lab:62s} " + ' | '.join(f"{a}-{str(b)[2:]} {w / max(n, 1):.1%} of {n}" for (a, b), (w, n) in zip(P, out)) +
               f" | p={pv:.3f} | {'PASSES' if ok else 'fails'}")
    txt.append(f"      by season: {by}")
    return ok


passes = []
T25, B25, B50 = .75, .25, .5
# 1 PRESSURE: defense d pressure top 25% vs offense o pressured EPA bottom 25% -> defense's team spread; Under
txt.append('\n1 PRESSURE')
hd, ad = side_flags(lambda o, d: (g[f'{d}_press4_p'] >= T25) & (g[f'{o}_prs_epa_p'] <= B25))    # flag = the OFFENSE o is in trouble
res = spread_bets(ad, hd)                                    # bet the DEFENSE's team: home defense flags when away offense (o='a') trouble
passes.append(('1 pressure - defense team spread', report('pressure D vs weak-under-pressure O -> defense team spread', res, P_PRS)))
passes.append(('1 pressure - Under', report('pressure D vs weak-under-pressure O -> Under', -g.rt[hd | ad], P_PRS)))
# 2 DEEP
txt.append('\n2 DEEP PASSING')
ho, ao = side_flags(lambda o, d: (g[f'{o}_deep_p'] >= T25) & (g[f'{d}_exp_allow_p'] >= T25))
passes.append(('2a deep vs leaky - offense spread', report('(a) deep O vs D allowing big pass plays -> offense spread', spread_bets(ho, ao), P_PBP)))
passes.append(('2a deep vs leaky - Over', report('(a) deep O vs D allowing big pass plays -> Over', g.rt[ho | ao], P_PBP)))
ho, ao = side_flags(lambda o, d: (g[f'{o}_deep_p'] >= T25) & (g[f'{d}_exp_allow_p'] <= B25))
passes.append(('2b deep vs stingy - defense spread', report('(b) deep O vs D stopping big pass plays -> defense team spread', spread_bets(ao, ho), P_PBP)))
passes.append(('2b deep vs stingy - Under', report('(b) deep O vs D stopping big pass plays -> Under', -g.rt[ho | ao], P_PBP)))
# 3 RUN/PASS MISMATCH
txt.append('\n3 RUN/PASS MISMATCH')
ho, ao = side_flags(lambda o, d: (g[f'{o}_proe_p'] <= B25) & (g[f'{d}_rush_allow_p'] >= T25) & (g[f'{d}_pass_allow_p'] <= B50))
passes.append(('3a run O vs soft run D - spread', report('(a) run-heavy O vs D soft vs run, good vs pass -> offense spread', spread_bets(ho, ao), P_PBP)))
passes.append(('3a run O vs soft run D - Over', report('(a) run-heavy O vs D soft vs run, good vs pass -> Over', g.rt[ho | ao], P_PBP)))
ho, ao = side_flags(lambda o, d: (g[f'{o}_proe_p'] >= T25) & (g[f'{d}_pass_allow_p'] >= T25) & (g[f'{d}_rush_allow_p'] <= B50))
passes.append(('3b pass O vs soft pass D - spread', report('(b) pass-heavy O vs D soft vs pass, good vs run -> offense spread', spread_bets(ho, ao), P_PBP)))
passes.append(('3b pass O vs soft pass D - Over', report('(b) pass-heavy O vs D soft vs pass, good vs run -> Over', g.rt[ho | ao], P_PBP)))
# 4 COVERAGE
txt.append('\n4 COVERAGE')
ho, ao = side_flags(lambda o, d: (g[f'{d}_man_rate_p'] >= T25) & (g[f'{o}_man_epa_p'] >= T25))
passes.append(('4 man D vs man-beating O - spread', report('man-heavy D vs O that beats man -> offense spread', spread_bets(ho, ao), P_COV)))
passes.append(('4 man D vs man-beating O - Over', report('man-heavy D vs O that beats man -> Over', g.rt[ho | ao], P_COV)))
# 5 PACE (lower seconds = faster)
txt.append('\n5 PACE')
fast = (g.h_pace_p <= B25) & (g.a_pace_p <= B25)
slow = (g.h_pace_p >= T25) & (g.a_pace_p >= T25) & (g.h_proe_p <= B50) & (g.a_proe_p <= B50)
passes.append(('5a both fast - Over', report('(a) both offenses fastest 25% -> Over', g.rt[fast.fillna(False)], P_PBP)))
passes.append(('5b both slow+run - Under', report('(b) both slowest 25% and run-leaning -> Under', -g.rt[slow.fillna(False)], P_PBP)))
# 6 GAME SCRIPT: favorites by 3+
txt.append('\n6 GAME SCRIPT (favorites by 3+)')
hf = g.spread_line >= 3; af = g.spread_line <= -3
fav_lp = np.where(hf, g.h_lead_proe_p, np.where(af, g.a_lead_proe_p, np.nan))
fav_res = np.where(hf, g.rs_home, -g.rs_home)
s = pd.Series(fav_res, index=g.index)
passes.append(('6a keeps throwing - favorite', report('(a) favorite keeps throwing when leading -> favorite spread', s[pd.Series(fav_lp >= T25, index=g.index)], P_PBP)))
passes.append(('6b sits on lead - underdog', report('(b) favorite sits on the lead -> underdog spread', -s[pd.Series(fav_lp <= B25, index=g.index)], P_PBP)))
txt.append(f"\nSUMMARY: {sum(ok for _, ok in passes)} of {len(passes)} bet lines pass: " + (', '.join(k for k, ok in passes if ok) or 'none'))
open(os.path.join(HERE, 'results', 'style_tests.txt'), 'w').write('\n'.join(txt) + '\n')
print('\n'.join(txt))

# ---- 47b robustness of 6b
txt.append('\n47b ROBUSTNESS of 6b (favorite sits on the lead -> underdog spread):')
lp = pd.Series(fav_lp, index=g.index); size = g.spread_line.abs()
home_fav = pd.Series(np.where(hf, True, np.where(af, False, np.nan)), index=g.index)
for lab, m in (('cutoff bottom 20%', lp <= .20), ('cutoff bottom 33%', lp <= 1 / 3), ('bottom 25%, favorite 3-6.5', (lp <= B25) & (size < 7)),
               ('bottom 25%, favorite 7+', (lp <= B25) & (size >= 7)), ('bottom 25%, HOME favorite', (lp <= B25) & (home_fav == True)),
               ('bottom 25%, ROAD favorite', (lp <= B25) & (home_fav == False))):
    report(lab, -s[m.fillna(False)], P_PBP)
open(os.path.join(HERE, 'results', 'style_tests.txt'), 'w').write('\n'.join(txt) + '\n')
print('\n'.join(txt[txt.index('\n47b ROBUSTNESS of 6b (favorite sits on the lead -> underdog spread):'):]))
