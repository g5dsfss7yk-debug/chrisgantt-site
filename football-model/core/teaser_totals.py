"""Amendment 40 (Chris, Dec 3): NFL 6-pt teaser leg on the game total.
python core/teaser_totals.py -> core/results/teaser_totals.txt
(A) the card's CENTERED total pick teased 6 its way (same predictions and centering as balance.py, N=100);
(B) no model: every Over / every Under teased 6. Pass = 73.9% per leg both periods, 100+ each, pushes out."""
import os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import nfl

NEED, P = 0.739, ((2021, 2023), (2024, 2026))


def preds(f):                                    # = balance.preds(nfl, f, None, 'ols', nfl.FIRST_FIT)
    f = f.copy(); f['pt'] = np.nan; nfl.TOTAL_MODE = 'ols'
    for S in range(nfl.FIRST_FIT + 1, 2027):
        bt, _ = nfl.fit(f[f.season.between(nfl.FIRST_FIT, S - 1)], 'total')
        te = f.season == S
        f.loc[te, 'pt'] = nfl.design(f[te], 'total').values @ bt.values
    return f


def centered(f, N=100):                          # = balance.run CENTERED edge
    f = f.sort_values('gameday').reset_index(drop=True)
    raw = (f.pt - f.total_line).values; keys = (f.season * 100 + f.week.fillna(0)).values
    cen = np.full(len(f), np.nan)
    for k in np.unique(keys):
        idx = np.where(keys == k)[0]; first = idx.min()
        prev = raw[:first][~np.isnan(raw[:first])][-N:]
        if len(prev) >= N // 2:
            cen[idx] = np.median(prev)
    f['edge_c'] = raw - cen
    return f


def leg(f, over):                                # teased leg wins? (nan = push)
    r = f.total - np.where(over, f.total_line - 6, f.total_line + 6)
    return pd.Series(np.where(r == 0, np.nan, np.where(over, r > 0, r < 0)), index=f.index)


def line(lab, f, m, over):
    out, txt = [], []
    for a, b in P:
        s = m & f.season.between(a, b)
        w = leg(f[s], over[s]).dropna()
        out.append((int(w.sum()), len(w)))
    ok = all(n >= 100 and w / n >= NEED for w, n in out)
    by = []
    for y in range(P[0][0], P[1][1] + 1):
        w = leg(f[m & (f.season == y)], over[m & (f.season == y)]).dropna()
        if len(w):
            by.append(f"{y} {w.mean():.1%}/{len(w)}")
    return [f"  {lab:42s} {out[0][0]}/{out[0][1]} = {out[0][0] / max(out[0][1], 1):.1%} | {out[1][0]}/{out[1][1]} = "
            f"{out[1][0] / max(out[1][1], 1):.1%} | {'PASSES' if ok else 'fails'} (needs {NEED:.1%} both)",
            "      by season: " + ' | '.join(by)]


f = centered(preds(nfl.build(4)))
f = f[f.game_type.eq('REG') | f.game_type.notna()]
f = f[f.total.notna() & f.total_line.notna() & f.edge_c.notna() & f.season.between(P[0][0], P[1][1])]
pick_over = f.edge_c > 0
mid = f.total_line.between(41, 46)
txt = ['Amendment 40 - NFL 6-pt teaser leg on the game total (closing total, pushes out). 2021-23 | 2024-26.']
txt.append('(A) the card\'s total pick, teased 6 its way:')
txt += line('card pick, all games', f, f.index == f.index, pick_over)
txt += line('card pick, centered edge 2+', f, f.edge_c.abs() >= 2, pick_over)
txt += line('card pick = Over, teased down 6', f, pick_over, pick_over)
txt += line('card pick = Over, edge 2+', f, pick_over & (f.edge_c >= 2), pick_over)
txt += line('card pick = Under, teased up 6', f, ~pick_over, pick_over)
txt.append('(B) no model:')
allt = pd.Series(True, index=f.index)
txt += line('every Over teased down 6', f, allt, allt)
txt += line('every Under teased up 6', f, allt, ~allt)
txt.append('Diagnostic (not a pass rule): closing total 41-46')
txt += line('card pick, total 41-46', f, mid, pick_over)
txt += line('card pick = Over, total 41-46', f, mid & pick_over, pick_over)
txt += line('every Over teased, total 41-46', f, mid, allt)
open(os.path.join(HERE, 'results', 'teaser_totals.txt'), 'w').write('\n'.join(txt) + '\n')
print('\n'.join(txt))
