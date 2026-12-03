"""Amendment 43 (Chris, Dec 3): rule T dog teaser legs split by closing total (<= 44 vs > 44).
python core/teaser_lowtotal.py -> core/results/teaser_lowtotal.txt"""
import os, sys
from itertools import combinations
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import data

NEED = 0.739
g = data.nfl_schedules()
g = g[g.result.notna() & g.spread_line.notna() & g.total_line.notna() & g.season.between(2011, 2026)]
hd = g.spread_line.between(-2.5, -1.5); ad = g.spread_line.between(1.5, 2.5)
L = pd.concat([g[hd].assign(r=g.result[hd] - g.spread_line[hd] + 6),
               g[ad].assign(r=-(g.result[ad] - g.spread_line[ad]) + 6)])[['season', 'week', 'total_line', 'r']]
L = L[L.r != 0]; L['win'] = L.r > 0
P = (('2011-17', 2011, 2017), ('2018-26', 2018, 2026), ('2024-26', 2024, 2026))


def two(x):
    w = n = 0
    for _, wk in x.groupby(['season', 'week']):
        v = wk.win.values
        for c in combinations(range(len(v)), 2):
            n += 1; w += int(v[list(c)].all())
    return w, n


def block(lab, m, combos=False):
    out, txt = [], [lab]
    for per, a, b in P:
        x = L[m & L.season.between(a, b)]
        out.append((int(x.win.sum()), len(x)))
        s = f"   {per}: {x.win.mean():.1%} of {len(x)}"
        if combos:
            w, n = two(x); s += f" | 2-team same week {w / max(n, 1):.1%} of {n}"
        txt.append(s)
    ok = all(n >= 100 and w / n >= NEED for w, n in out[:2])
    txt.append('   by season: ' + ' | '.join(f"{y} {L[m & (L.season == y)].win.mean():.0%}/{int((m & (L.season == y)).sum())}"
                                             for y in range(2011, 2027) if (m & (L.season == y)).any()))
    txt.append(f"   {'PASSES' if ok else 'fails'} (needs {NEED:.1%} both periods, 100+ each)")
    return txt


txt = ['Amendment 43 - rule T dog teaser legs by closing total (pushes out).']
txt += block('ALL rule T legs (reference)', L.total_line > 0, True)
txt += block('total <= 44', L.total_line <= 44, True)
txt += block('total > 44', L.total_line > 44, True)
txt.append('Diagnostic bands (not a pass rule):')
for lab, lo, hi in (('<= 40', 0, 40), ('40.5-44', 40.5, 44), ('44.5-48', 44.5, 48), ('48.5+', 48.5, 99)):
    m = L.total_line.between(lo, hi)
    txt.append(f"   {lab:8s} " + ' | '.join(f"{per} {L[m & L.season.between(a, b)].win.mean():.1%} of {int((m & L.season.between(a, b)).sum())}" for per, a, b in P))
open(os.path.join(HERE, 'results', 'teaser_lowtotal.txt'), 'w').write('\n'.join(txt) + '\n')
print('\n'.join(txt))
