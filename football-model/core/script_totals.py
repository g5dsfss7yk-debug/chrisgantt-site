"""Amendment 48 (Chris, Dec 5: "Toledo kept running the ball and killing the clock"): GAME SCRIPT -> TOTALS.
Favorite by 3+ that SITS ON THE LEAD (runs most when up 8+ in Q3-4) -> Under; one that KEEPS THROWING -> Over.
python core/script_totals.py -> core/results/script_totals.txt. Rule written first in core/PROTOCOL.md (48)."""
import os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import data, cfb
from cfb import pval

T25, B25 = .75, .25
txt = ['Amendment 48 - game script -> totals (favorite by 3+; lead run rate = last 16 games before this one, 8+ games, 20+ plays',
       'leading by 8+ in Q3-4; percentile among teams as of that week). Closing totals, pushes out.',
       'PASS = 52.4%+ both periods, 100+ each, p < 0.05, AND 52.4%+ last 3 seasons.']


def report(lab, res, season, P):
    """res: signed result (> 0 = bet won), season: Series same index."""
    res = res[res != 0]; season = season.loc[res.index]
    out = [(int((res[season.between(a, b)] > 0).sum()), int(season.between(a, b).sum())) for a, b in P]
    pv = pval(out[0][0] + out[1][0], out[0][1] + out[1][1])
    ok = all(n >= 100 and w / n >= .524 for w, n in out[:2]) and pv < .05 and out[2][1] > 0 and out[2][0] / out[2][1] >= .524
    txt.append(f"  {lab:58s} " + ' | '.join(f"{a}-{str(b)[2:]} {w / max(n, 1):.1%} of {n}" for (a, b), (w, n) in zip(P, out)) +
               f" | p={pv:.3f} | {'PASSES' if ok else 'fails'}")
    txt.append('      by season: ' + ' | '.join(f"{y} {(res[season == y] > 0).mean():.0%}/{int((season == y).sum())}"
                                               for y in range(P[0][0], P[1][1] + 1) if (season == y).any()))
    return ok


def lines_for(name, fav_pct, rt, season, P, fav_size):
    """fav_pct: favorite's lead-RUN percentile (high = sits on lead). rt: total result (> 0 Over)."""
    ok = []
    txt.append(f'\n{name}')
    sits, throws = fav_pct >= T25, fav_pct <= B25
    ok.append(report('(a) favorite SITS ON THE LEAD -> Under', -rt[sits], season, P))
    ok.append(report('(b) favorite KEEPS THROWING -> Over', rt[throws], season, P))
    n_s, n_t = int(sits.sum()), int(throws.sum())
    txt.append(f'      bets: Unders {n_s}, Overs {n_t} -> Overs {n_t / max(n_s + n_t, 1):.0%}')
    txt.append('    robustness (not used to pass):')
    for lo, hi, lab in ((.80, .20, 'top/bottom 20%'), (2 / 3, 1 / 3, 'top/bottom 33%')):
        report(f'  {lab}: sits -> Under', -rt[fav_pct >= lo], season, P); report(f'  {lab}: throws -> Over', rt[fav_pct <= hi], season, P)
    for a, b, lab in ((3, 6.5, 'favorite 3-6.5'), (7, 99, 'favorite 7+')):
        m = fav_size.between(a, b)
        report(f'  {lab}: sits -> Under', -rt[sits & m], season, P); report(f'  {lab}: throws -> Over', rt[throws & m], season, P)
    return ok


def pre_week(tg, val_s, val_c, min_c, active=40):
    """tg: one row per team-game with season, wk, team, val_s/val_c sums. Rolling last 16 games (8+), value known before the
    week; percentile among teams active within `active` slates. Returns (season, wk, team, pct)."""
    tg = tg.sort_values(['team', 'season', 'wk']).copy()
    sl = tg[['season', 'wk']].drop_duplicates().sort_values(['season', 'wk']).reset_index(drop=True); sl['slate'] = range(len(sl))
    tg = tg.merge(sl, on=['season', 'wk']).sort_values(['team', 'slate'])
    gb = tg.groupby('team')
    s = gb[val_s].transform(lambda x: x.fillna(0).rolling(16, min_periods=8).sum())
    c = gb[val_c].transform(lambda x: x.fillna(0).rolling(16, min_periods=8).sum())
    tg['v'] = (s / c.where(c >= min_c))
    M = tg[['team', 'slate', 'v']].dropna()
    rows = []
    for i in sl.slate:
        prev = M[M.slate < i].sort_values('slate').groupby('team').tail(1)       # only games BEFORE this week
        prev = prev[prev.slate >= i - active]
        if len(prev) < 20:
            continue
        rows.append(prev[['team']].assign(slate=i, pct=prev.v.rank(pct=True).values))
    return pd.concat(rows, ignore_index=True).merge(sl, on='slate').drop(columns='slate')


passes = []
# ---------------------------------------------------------------- COLLEGE
pb = data.cfb_pbp(range(2014, 2027))
pb = pb[(pb.rush == 1) | (pb['pass'] == 1) | (pb.sack == 1)].copy()
pb['wk'] = np.where(pb.season_type == 'postseason', 99, pb.week)
lead = ((pb.pos_team_score - pb.def_pos_team_score) >= 8) & pb.period.isin([3, 4])
pb['lr_s'] = ((pb.rush == 1) & (pb['pass'] != 1) & (pb.sack != 1) & lead).astype(int)     # run while leading
pb['lr_c'] = lead.astype(int)
tg = pb.groupby(['game_id', 'pos_team']).agg(season=('season', 'first'), wk=('wk', 'first'), lr_s=('lr_s', 'sum'),
                                             lr_c=('lr_c', 'sum')).reset_index().rename(columns={'pos_team': 'team'})
PRE = pre_week(tg, 'lr_s', 'lr_c', 20)
gm = pb.groupby('game_id').agg(season=('season', 'first'), wk=('wk', 'first'), home=('home', 'first'), away=('away', 'first')).reset_index()
L = cfb.lines(range(2017, 2027))
gm = gm.merge(L, on='game_id', how='inner')
gm = gm[gm.season.between(2017, 2026) & gm.home_score.notna()]
late = gm.season >= 2023
gm['sp'] = np.where(late, gm.spread_dk, gm.spread_med); gm['tl'] = np.where(late, gm.total_dk, gm.total_med)
gm = gm[gm.sp.notna() & gm.tl.notna()]
for s, c in (('h', 'home'), ('a', 'away')):
    gm = gm.merge(PRE.rename(columns={'team': c, 'pct': f'{s}_pct'}), on=['season', 'wk', c], how='left')
hf, af = gm.sp <= -3, gm.sp >= 3                                   # college spread: negative = home favored
fav_pct = pd.Series(np.where(hf, gm.h_pct, np.where(af, gm.a_pct, np.nan)), gm.index)
rt = (gm.home_score + gm.away_score) - gm.tl
m = fav_pct.notna()
txt.append(f'\nCOLLEGE: {int(m.sum())} games with a favorite by 3+ and a lead-run value (EARLY = median close, LATE = DK close)')
passes += lines_for('COLLEGE game script -> totals', fav_pct[m], rt[m], gm.season[m], ((2017, 2022), (2023, 2026), (2024, 2026)),
                    gm.sp.abs()[m])
tol = gm[(gm.season == 2026) & ((gm.home == 'Toledo') | (gm.away == 'Toledo'))].sort_values('wk').tail(1)
TOL = PRE[(PRE.team == 'Toledo') & (PRE.season == 2026)].sort_values('wk').tail(1)
txt.append(f"  (for reference, not a test: Toledo's latest 2026 lead-run percentile = {TOL.pct.iloc[0]:.0%} as of week {TOL.wk.iloc[0]})"
           if len(TOL) else '  (Toledo: no 2026 value)')

# ---------------------------------------------------------------- NFL (47's numbers: lead pass rate over expected)
src = open(os.path.join(HERE, 'style_tests.py')).read().split('\npasses = []')[0]
ns = {'__file__': os.path.join(HERE, 'style_tests.py'), '__name__': 'style48'}
exec(compile(src, 'style_tests.py', 'exec'), ns)
g = ns['g']
hf, af = g.spread_line >= 3, g.spread_line <= -3                  # nflverse spread_line: positive = home favored
fav_pct = pd.Series(np.where(hf, 1 - g.h_lead_proe_p, np.where(af, 1 - g.a_lead_proe_p, np.nan)), g.index)   # high = runs more
m = fav_pct.notna()
txt.append(f'\nNFL: {int(m.sum())} games with a favorite by 3+ and a lead value (nflverse closing total)')
passes += lines_for('NFL game script -> totals', fav_pct[m], g.rt[m], g.season[m], ((2011, 2017), (2018, 2026), (2024, 2026)),
                    g.spread_line.abs()[m])

txt.append(f"\nSUMMARY: {sum(passes)} of {len(passes)} bet lines pass.")
open(os.path.join(HERE, 'results', 'script_totals.txt'), 'w').write('\n'.join(txt) + '\n')
print('\n'.join(txt))
