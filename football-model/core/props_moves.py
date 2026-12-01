"""Amendment 37 diagnostic: do DK prop line moves (open -> last) point the right way? python core/props_moves.py"""
import os, sys, warnings
import numpy as np, pandas as pd
warnings.filterwarnings('ignore')
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import props_nfl as P, props_recent as R


def main():
    f = P.features(4)
    dk = R.fetch_list(2026, 100, tag='_open')
    txt = [f"Amendment 37 - DK 2026 prop line moves (open -> last), weeks 1-12. {len(dk)} props, {dk.open.notna().mean():.0%} with an opening line."]
    allm = []
    for st in R.TYPES.values():
        x = P.stat_rows(f, st); F = P.fit_stat(x, st)
        d = x.drop(columns='line').merge(dk[dk.stat == st][['game_id', 'k1', 'line', 'open']], on=['game_id', 'k1'])
        d = d[(d[st] != d.line) & d.open.notna()].copy()
        p, _ = P.predict(d, F, st)
        d['over'] = (d[st] > d.line).astype(float); d['mv'] = d.line - d.open; d['model_over'] = p > 0.5
        g = pd.cut(d.mv, [-1e9, -2, -1e-9, 1e-9, 2 - 1e-9, 1e9], labels=['down 2+', 'down <2', 'no move', 'up <2', 'up 2+'])
        by = ' | '.join(f"{k} {v['mean']:.1%} ({int(v['size'])})" for k, v in d.groupby(g).over.agg(['mean', 'size']).iterrows())
        m = d[d.mv != 0]; fol = np.where(m.mv > 0, m.over == 1, m.over == 0)
        agree = m[(m.mv > 0) == m.model_over]; dis = m[(m.mv > 0) != m.model_over]
        hit = lambda z: np.where(z.model_over, z.over == 1, z.over == 0).mean()
        txt.append(f"\n{st}: n={len(d)}  overall Over {d.over.mean():.1%}\n  Over rate by move: {by}")
        txt.append(f"  FOLLOW THE MOVE (moved props): {fol.mean():.1%} of {len(m)}")
        txt.append(f"  model pick when it AGREES with the move: {hit(agree):.1%} of {len(agree)} | DISAGREES: {hit(dis):.1%} of {len(dis)}")
        allm.append(m.assign(fol=fol))
    A = pd.concat(allm)
    txt.append(f"\nALL stats: follow the move {A.fol.mean():.1%} of {len(A)}; moves of 2+: {A[A.mv.abs() >= 2].fol.mean():.1%} of {(A.mv.abs() >= 2).sum()}")
    open(os.path.join(HERE, 'results', 'props_moves.txt'), 'w').write('\n'.join(txt) + '\n')
    print('\n'.join(txt))


if __name__ == '__main__':
    main()
