"""Amendment 41 (Chris, Dec 3): NFL 3-team 6-pt teasers built from rule T legs (dog +1.5..+2.5, closing line).
python core/teaser3.py -> core/results/teaser3.txt"""
import os, sys
from itertools import combinations
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import data

g = data.nfl_schedules()
g = g[g.result.notna() & g.spread_line.notna() & g.season.between(2011, 2026)]
hd = g.spread_line.between(-2.5, -1.5); ad = g.spread_line.between(1.5, 2.5)
L = pd.concat([g[hd].assign(r=g.result[hd] - g.spread_line[hd] + 6),
               g[ad].assign(r=-(g.result[ad] - g.spread_line[ad]) + 6)])[['season', 'week', 'game_id', 'r']]
L['win'] = np.where(L.r == 0, np.nan, L.r > 0)


def american(p):
    if not p or p >= 1:
        return 'n/a'
    d = 1 / p
    return f"+{(d - 1) * 100:.0f}" if d >= 2 else f"-{100 / (d - 1):.0f}"


def combos(x, k):
    w = n = 0
    for _, wk in x.groupby(['season', 'week']):
        v = wk.win.values
        for c in combinations(range(len(v)), k):
            vals = v[list(c)]
            if np.isnan(vals).any():
                continue
            n += 1; w += int(vals.all())
    return w, n


def row(lab, x):
    legs = x.win.dropna()
    w2, n2 = combos(x, 2); w3, n3 = combos(x, 3)
    wk = x.groupby(['season', 'week']).size()
    p2, p3 = w2 / max(n2, 1), w3 / max(n3, 1)
    return (f"  {lab:14s} legs {legs.mean():.1%} of {len(legs)} | 2-team {p2:.1%} of {n2} (breaks even at {american(p2)}) | "
            f"3-team {p3:.1%} of {n3} (breaks even at {american(p3)}) | weeks with 3+ legs {int((wk >= 3).sum())} of {g[g.season.between(x.season.min(), x.season.max())].groupby(['season', 'week']).ngroups}")


txt = ['Amendment 41 - NFL 3-team 6-pt teasers from rule T legs (dog +1.5..+2.5, closing line). Same-week combos, pushes out.',
       'A teaser is worth betting only if DK pays MORE than the break-even price shown (read DK\'s price on the slip).']
for lab, a, b in (('EARLY 2011-17', 2011, 2017), ('LATE 2018-26', 2018, 2026), ('LAST 3 2024-26', 2024, 2026)):
    txt.append(row(lab, L[L.season.between(a, b)]))
txt.append('By season:')
for y in range(2011, 2027):
    txt.append(row(str(y), L[L.season == y]))
open(os.path.join(HERE, 'results', 'teaser3.txt'), 'w').write('\n'.join(txt) + '\n')
print('\n'.join(txt))
