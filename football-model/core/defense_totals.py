"""Amendment 45 (Chris, Dec 4): defense matchups and totals.
TEST 1: both defenses top 8 (known before kickoff) -> Under? TEST 2: defense-first total vs the card's main centered total.
python core/defense_totals.py -> core/results/defense_totals.txt"""
import os, sys, json
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import nfl, cfb, defense
from cfb import pval

H = json.load(open(os.path.join(HERE, 'results', 'nfl_test.json')))['H']
P = (('2011-17', 2011, 2017), ('2018-26', 2018, 2026), ('2024-26', 2024, 2026))
OFF = [('pass_epa', 1), ('rush_epa', 1), ('success', 1), ('explosive', 1), ('sack_rate', -1), ('turnovers', -1)]

# ---- pre-kickoff defense/offense ranks per game
cache = os.path.join(nfl.CACHE, f'def_ranks_H{H}.pkl')
if os.path.exists(cache):
    DR = pd.read_pickle(cache)
else:
    tg = nfl.team_games(range(2009, 2027))
    sl = tg.groupby(['season', 'week']).size().reset_index()[['season', 'week']].sort_values(['season', 'week']).reset_index(drop=True)
    sl['slate_i'] = range(len(sl)); tg = tg.merge(sl, on=['season', 'week'])
    rows = []
    for i, r in sl.iterrows():
        if r.season < 2011:
            continue
        hist = tg[(tg.slate_i < i) & (tg.season >= r.season - 1)]
        R = cfb.ratings_for_slate(hist, H, i)
        teams = sorted(R['pass_epa'][1].index)
        D, Rk, _ = defense.build(R, teams)
        oz = pd.DataFrame({s: sg * R[s][1].reindex(D.index) for s, sg in OFF})
        oc = ((oz - oz.mean()) / oz.std(ddof=0)).mean(axis=1)
        orank = oc.rank(ascending=False, method='min')
        cur = hist[hist.season == r.season]
        n3 = cur.groupby('defteam').size()
        A3, R3 = defense.last3(cur, teams, r.season) if len(cur) else (None, None)
        for t in D.index:
            l3 = int(R3.loc[t, 'composite']) if R3 is not None and t in R3.index and n3.get(t, 0) >= 3 else np.nan
            rows.append(dict(season=r.season, week=r.week, team=t, d_comp=D.loc[t, 'composite'], d_rank=int(Rk.loc[t, 'composite']),
                             d_rank3=l3, o_rank=int(orank.loc[t])))
    DR = pd.DataFrame(rows); DR.to_pickle(cache)

g = nfl.schedule()
g = g[g.season.between(2011, 2026) & g.total.notna() & g.total_line.notna()][['game_id', 'season', 'week', 'gameday', 'home_team', 'away_team', 'total', 'total_line']]
for side, col in (('h', 'home_team'), ('a', 'away_team')):
    g = g.merge(DR.rename(columns={c: f'{side}_{c}' for c in ('team', 'd_comp', 'd_rank', 'd_rank3', 'o_rank')}),
                left_on=['season', 'week', col], right_on=['season', 'week', f'{side}_team'], how='left')
g = g[g.h_d_rank.notna() & g.a_d_rank.notna()]
g['res'] = g.total - g.total_line
g = g[g.res != 0]
under = g.res < 0


def rate(m, side_under=True):
    out = []
    for lab, a, b in P:
        s = m & g.season.between(a, b)
        w = (under[s] if side_under else ~under[s])
        out.append((int(w.sum()), int(s.sum())))
    p = pval(out[0][0] + out[1][0], out[0][1] + out[1][1])
    ok = all(n >= 100 and w / n >= .524 for w, n in out[:2]) and p < .05
    return out, p, ok


def show(lab, m, side_under=True):
    out, p, ok = rate(m, side_under)
    by = ' | '.join(f"{y} {(under if side_under else ~under)[m & (g.season == y)].mean():.0%}/{int((m & (g.season == y)).sum())}"
                    for y in range(2011, 2027) if (m & (g.season == y)).any())
    return [f"  {lab:55s} " + ' | '.join(f"{P[k][0]} {w / max(n, 1):.1%} of {n}" for k, (w, n) in enumerate(out)) +
            f" | p={p:.3f} | {'PASSES' if ok else 'fails'}", f"      by season: {by}"]


T8, B8 = 8, 25   # top 8 = rank <= 8; bottom 8 = rank >= 25 (of 32)
txt = ['Amendment 45 - defense matchups and totals (ranks known before kickoff, closing total, pushes out).',
       'TEST 1 - MATCHUP (Under hit rate; pass = 52.4%+ both periods, 100+ each, p < 0.05)']
txt += show('BOTH defenses top 8 (season rank) -> Under', (g.h_d_rank <= T8) & (g.a_d_rank <= T8))
txt += show('BOTH top 8 by LAST-3 rank -> Under', (g.h_d_rank3 <= T8) & (g.a_d_rank3 <= T8))
txt += show('BOTH top 8 by season AND last-3 -> Under', (g.h_d_rank <= T8) & (g.a_d_rank <= T8) & (g.h_d_rank3 <= T8) & (g.a_d_rank3 <= T8))
txt += show('BOTH defenses bottom 8 -> Over', (g.h_d_rank >= B8) & (g.a_d_rank >= B8), side_under=False)
txt += show('a top-8 defense vs a bottom-8 offense -> Under', ((g.h_d_rank <= T8) & (g.a_o_rank >= B8)) | ((g.a_d_rank <= T8) & (g.h_o_rank >= B8)))
txt += show('ALL games -> Under (reference)', g.res == g.res)

# ---- TEST 2: defense-first vs main centered total
f = nfl.build(H); nfl.TOTAL_MODE = 'ols'; f['pt'] = np.nan
for S in range(nfl.FIRST_FIT + 1, 2027):
    bt, _ = nfl.fit(f[f.season.between(nfl.FIRST_FIT, S - 1)], 'total')
    te = f.season == S
    f.loc[te, 'pt'] = nfl.design(f[te], 'total').values @ bt.values
f = f.sort_values('gameday').reset_index(drop=True)
raw = (f.pt - f.total_line).values; keys = (f.season * 100 + f.week.fillna(0)).values; cen = np.full(len(f), np.nan)
for k in np.unique(keys):
    idx = np.where(keys == k)[0]; first = idx.min()
    prev = raw[:first][~np.isnan(raw[:first])][-100:]
    if len(prev) >= 50:
        cen[idx] = np.median(prev)
f['edge_c'] = raw - cen
g = g.merge(f[['game_id', 'edge_c']], on='game_id', how='left')
g = g[g.edge_c.notna()]
under = g.res < 0
main_under = g.edge_c < 0
df_under = (g.h_d_comp + g.a_d_comp) > 0
txt.append('\nTEST 2 - DEFENSE-FIRST vs MAIN centered total (same games). hit rate | share of picks that are Unders')
res = {}
for lab, pu in (('MAIN centered total', main_under), ('DEFENSE-FIRST total', df_under)):
    line = []
    for per, a, b in P:
        s = g.season.between(a, b)
        hit = (pu[s] == under[s]).mean(); res[(lab, per)] = hit
        line.append(f"{per} {hit:.1%} of {int(s.sum())} (Unders {pu[s].mean():.0%})")
    txt.append(f"  {lab:22s} " + ' | '.join(line))
    txt.append('      by season: ' + ' | '.join(f"{y} {(pu[g.season == y] == under[g.season == y]).mean():.0%}" for y in range(2011, 2027) if (g.season == y).any()))
dis = main_under != df_under
line = []
for per, a, b in P:
    s = dis & g.season.between(a, b)
    line.append(f"{per}: defense-first right {(df_under[s] == under[s]).mean():.1%} of {int(s.sum())}")
txt.append('  WHEN THEY DISAGREE:     ' + ' | '.join(line))
both = all(res[('DEFENSE-FIRST total', per)] > res[('MAIN centered total', per)] and res[('DEFENSE-FIRST total', per)] >= .524 for per in ('2011-17', '2018-26'))
txt.append(f"  Verdict (amendment 45): defense-first {'REPLACES' if both else 'does NOT replace'} the main total (needs higher AND 52.4%+ in both periods).")
open(os.path.join(HERE, 'results', 'defense_totals.txt'), 'w').write('\n'.join(txt) + '\n')
print('\n'.join(txt))
