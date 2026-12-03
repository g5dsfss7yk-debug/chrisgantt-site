"""Amendment 44 (Chris, Dec 3): moneyline parlays of the card's straight-up picks (walk-forward, closing moneylines).
python core/ml_parlays.py -> core/results/ml_parlays.txt"""
import os, sys, json
from itertools import combinations
from math import erf, sqrt
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import nfl

H = json.load(open(os.path.join(HERE, 'results', 'nfl_test.json')))['H']
f = nfl.walk_forward(nfl.build(H))
f = f[f.season.between(2011, 2026) & f.result.notna() & f.pm.notna() & f.home_moneyline.notna() & f.away_moneyline.notna() & (f.result != 0)].copy()
ph = np.array([0.5 * (1 + erf(m / (s * sqrt(2)))) for m, s in zip(f.pm, f.sd)])
home = ph > 0.5
f['ch'] = np.where(home, ph, 1 - ph)
ml = np.where(home, f.home_moneyline, f.away_moneyline)
f['dec'] = np.where(ml < 0, 1 + 100 / -ml, 1 + ml / 100)
f['win'] = np.where(home, f.result > 0, f.result < 0)
P = (('2011-17', 2011, 2017), ('2018-26', 2018, 2026), ('2024-26', 2024, 2026))


def combos(x, k):
    wins, profit = 0, []
    for _, wk in x.groupby(['season', 'week']):
        d, w = wk.dec.values, wk.win.values
        for c in combinations(range(len(d)), k):
            c = list(c); hit = w[c].all()
            wins += int(hit); profit.append(np.prod(d[c]) - 1 if hit else -1.0)
    return wins, np.array(profit)


txt = ['Amendment 44 - moneyline parlays of the card\'s straight-up picks (closing moneylines, same-week combos).']
res = {}
for lab, thr in (('ALL picks', 0.5), ('model chance 60%+', 0.6), ('model chance 70%+', 0.7)):
    txt.append(lab)
    x0 = f[f.ch >= thr]
    for per, a, b in P:
        x = x0[x0.season.between(a, b)]
        s = f"   {per}: singles {x.win.mean():.1%} of {len(x)} ROI {np.mean(np.where(x.win, x.dec - 1, -1)):+.1%}"
        for k in (2, 3):
            w, pr = combos(x, k)
            s += f" | {k}-leg {w / max(len(pr), 1):.1%} of {len(pr)} ROI {pr.mean() if len(pr) else float('nan'):+.1%}"
            res[(lab, per, k)] = (len(pr), pr.mean() if len(pr) else float('nan'))
        txt.append(s)
    for k in (2, 3):
        ok = all(res[(lab, per, k)][0] >= 100 and res[(lab, per, k)][1] > 0 for per in ('2011-17', '2018-26'))
        txt.append(f"   {k}-leg verdict: {'PASSES (ROI > 0 both periods)' if ok else 'fails'}")
    by = []
    for y in range(2011, 2027):
        x = x0[x0.season == y]
        _, pr = combos(x, 2)
        if len(pr):
            by.append(f"{y} {pr.mean():+.0%}/{len(pr)}")
    txt.append('   2-leg ROI by season: ' + ' | '.join(by))
open(os.path.join(HERE, 'results', 'ml_parlays.txt'), 'w').write('\n'.join(txt) + '\n')
print('\n'.join(txt))
