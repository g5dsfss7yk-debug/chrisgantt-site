"""Bet every model winner at the moneyline (core/PROTOCOL.md amendment 31). python core/winners.py -> core/results/winners.txt"""
import os, sys, json, math
import numpy as np, pandas as pd
from math import erf, sqrt
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import cfb, nfl, approaches as A

txt, res = ['Bet every model winner at the moneyline (amendment 31). Profit per $1.'], {}
be = lambda ml: np.where(ml < 0, -ml / (-ml + 100), 100 / (ml + 100))
pay = lambda ml: np.where(ml < 0, 100 / -ml, ml / 100)


def table(name, f, hml, aml, margin, P):
    f = f.copy(); f['hml'] = hml; f['aml'] = aml; f['margin'] = margin
    f = f[f.pm.notna() & f.sd.notna() & f.hml.notna() & f.aml.notna() & (f.hml != 0) & (f.aml != 0) & f.margin.notna() & (f.margin != 0)]
    ph = np.array([0.5 * (1 + erf(m / (s * sqrt(2)))) for m, s in zip(f.pm, f.sd)])
    home = ph >= 0.5
    ml = np.where(home, f.hml, f.aml); ch = np.where(home, ph, 1 - ph)
    won = np.where(home, f.margin > 0, f.margin < 0)
    f['ml'] = ml; f['val'] = ch - be(ml); f['profit'] = np.where(won, pay(ml), -1.0); f['won'] = won
    txt.append(f'\n===== {name}')
    def line(lab, m):
        out = []
        for per in P:
            x = f[m & f.season.between(*per)]
            out.append((len(x), int(x.won.sum()), float(x.profit.mean()) if len(x) else float('nan'), x.profit.values))
        allp = np.concatenate([o[3] for o in out])
        t = allp.mean() / (allp.std(ddof=1) / math.sqrt(len(allp))) if len(allp) > 2 else 0
        p = 0.5 * math.erfc(t / math.sqrt(2))
        ok = all(o[0] >= 100 and o[2] > 0 for o in out) and p < 0.05
        txt.append(f"  {lab:34s} {out[0][1]}-{out[0][0] - out[0][1]} ROI {out[0][2]:+.1%} | {out[1][1]}-{out[1][0] - out[1][1]} ROI {out[1][2]:+.1%} | p={p:.3f} | {'TESTED PICK' if ok else 'LEAN'}")
        res[f'{name}|{lab}'] = dict(p1=[out[0][0], out[0][1], out[0][2]], p2=[out[1][0], out[1][1], out[1][2]], p=p, passes=ok)
    allm = pd.Series(True, f.index)
    line('every game', allm)
    line('  heavy favorites (-300 or shorter)', f.ml <= -300)
    line('  -299 to +100', (f.ml > -300) & (f.ml < 100))
    line('  underdogs (+100 or longer)', f.ml >= 100)
    line('only with value 0+ (beats break-even)', f.val >= 0)
    line('only with value 3+ pts', f.val >= 0.03)
    by = []
    for y in range(P[0][0], P[1][1] + 1):
        x = f[f.season == y]
        if len(x):
            by.append(f"{y}: {x.won.mean():.0%} won, ROI {x.profit.mean():+.1%}")
    txt.append('  every game by season: ' + ' | '.join(by))


cfb.EXTRA[:] = cfb.EXTRA_ALL
fc = cfb.build(4).merge(cfb.extras(), on='game_id', how='left')
for x in cfb.EXTRA_ALL:
    fc[f'm_{x}'] = fc[f'm_{x}'].fillna(0.0); fc[f't_{x}'] = fc[f't_{x}'].fillna(0.0)
pc = A.base_preds(cfb, fc, None, 3, 'median')
pc = A.recalibrate(pc, pc.home_score - pc.away_score, pc.home_score + pc.away_score)
late = pc.season >= 2023
table('COLLEGE (2020-22 median ML / 2023-26 DK ML)', pc, np.where(late, pc.hml_dk, pc.hml_med), np.where(late, pc.aml_dk, pc.aml_med),
      pc.home_score - pc.away_score, ((2020, 2022), (2023, 2026)))
pn = A.base_preds(nfl, nfl.build(4), None, None, 'ols')
table('NFL (2021-23 / 2024-26 closing ML)', pn, pn.home_moneyline, pn.away_moneyline, pn.result, ((2021, 2023), (2024, 2026)))
open(os.path.join(HERE, 'results', 'winners.txt'), 'w').write('\n'.join(txt) + '\n')
json.dump(res, open(os.path.join(HERE, 'results', 'winners.json'), 'w'), indent=1, default=float)
print('\n'.join(txt))
