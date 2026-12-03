"""Amendment 42 (Chris, Dec 3): same-game dog/favorite + Over/Under combos, incl. same-game teasers.
python core/combos.py -> core/results/combos.txt"""
import os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import data

g = data.nfl_schedules()
g = g[g.result.notna() & g.spread_line.notna() & g.total_line.notna() & g.season.between(2011, 2026) & (g.spread_line != 0)].copy()
# spread_line > 0: home favored by spread_line. dog margin vs spread: home dog if spread_line < 0
dogm = np.where(g.spread_line < 0, g.result - g.spread_line, -(g.result - g.spread_line))   # > 0 dog covers
g['dog'] = dogm; g['fav'] = -dogm; g['ou'] = g.total - g.total_line                         # > 0 Over
g['T'] = g.spread_line.abs().between(1.5, 2.5)


def american(p):
    if not p or p >= 1 or p <= 0:
        return 'n/a'
    d = 1 / p
    return f"+{(d - 1) * 100:.0f}" if d >= 2 else f"-{100 / (d - 1):.0f}"


def stat(x, a, b):
    m = (a != 0) & (b != 0)
    a, b = a[m] > 0, b[m] > 0
    n = int(m.sum())
    if not n:
        return None
    both = float((a & b).mean()); ind = float(a.mean() * b.mean())
    return both, ind, n


COMBOS = [('1 dog + Under, every dog', lambda x: (x.dog, -x.ou), None),
          ('2 dog + Under, dog +1.5..2.5', lambda x: (x.dog, -x.ou), 'T'),
          ('3 favorite + Over, every game', lambda x: (x.fav, x.ou), None),
          ('4 dog + Over, every dog', lambda x: (x.dog, x.ou), None),
          ('5 favorite + Under, every game', lambda x: (x.fav, -x.ou), None),
          ('6 TEASE dog+6 & Under+6 (dog 1.5..2.5)', lambda x: (x.dog + 6, -(x.ou) + 6), 'T'),
          ('7 TEASE dog+6 & Over-6 (dog 1.5..2.5)', lambda x: (x.dog + 6, x.ou + 6), 'T')]
txt = ['Amendment 42 - same-game combos (closing spread/total, pushes out). both-hit | if unrelated | breaks even at.',
       'Worth betting only if DK pays MORE than the break-even price (read DK\'s same-game price on the slip).']
for lab, fn, sub in COMBOS:
    txt.append(lab)
    for per, a_, b_ in (('2011-17', 2011, 2017), ('2018-26', 2018, 2026), ('2024-26', 2024, 2026)):
        x = g[g.season.between(a_, b_) & (g[sub] if sub else True)]
        s = stat(x, *fn(x))
        txt.append(f"   {per}: both {s[0]:.1%} of {s[2]} | unrelated {s[1]:.1%} (lift {s[0] - s[1]:+.1%}) | breaks even at {american(s[0])}")
    by = []
    for y in range(2011, 2027):
        x = g[(g.season == y) & (g[sub] if sub else True)]
        s = stat(x, *fn(x))
        if s:
            by.append(f"{y} {s[0]:.0%}/{s[2]}")
    txt.append('   by season: ' + ' | '.join(by))
open(os.path.join(HERE, 'results', 'combos.txt'), 'w').write('\n'.join(txt) + '\n')
print('\n'.join(txt))
