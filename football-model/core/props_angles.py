"""Amendment 36 diagnostic: three non-average angles on DK 2026 prop lines. python core/props_angles.py"""
import os, sys, warnings
import numpy as np, pandas as pd
warnings.filterwarnings('ignore')
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import props_nfl as P, props_recent as R, data

DEF = {'pass': {'CB', 'S', 'SS', 'FS', 'DB', 'LB', 'OLB', 'ILB', 'MLB'}, 'rush': {'DE', 'DT', 'NT', 'DL', 'LB', 'OLB', 'ILB', 'MLB'}}


def main():
    pg = P.player_games().sort_values(['kick', 'game_id']).reset_index(drop=True)
    dk = R.fetch_list(2026, 100)
    sn = data.nfl_snaps([2025, 2026]); sn['k1'] = sn.player.map(lambda s: ' '.join(P.toks(s)))
    inj = data.nfl_injuries([2026])
    # team totals per game for shares
    tt = pg.groupby(['game_id', 'team'])[['targets', 'carries']].sum().rename(columns={'targets': 'team_tg', 'carries': 'team_car'})
    pg = pg.join(tt, on=['game_id', 'team'])
    pg = pg.merge(sn[['game_id', 'team', 'k1', 'offense_pct']].drop_duplicates(['game_id', 'team', 'k1']), on=['game_id', 'team', 'k1'], how='left')
    pg['tg_share'] = pg.targets / pg.team_tg.replace(0, np.nan); pg['car_share'] = pg.carries / pg.team_car.replace(0, np.nan)
    # defenders: last game's defense_pct before each week
    d = sn[sn.defense_snaps > 0].sort_values(['season', 'week'])
    dmaj = d.assign(maj=d.defense_pct >= 0.5)[['season', 'week', 'team', 'k1', 'maj', 'position']]
    inj = inj[inj.report_status.isin(['Out', 'Doubtful'])].assign(k1=lambda z: z.full_name.map(lambda s: ' '.join(P.toks(s))))
    def outs(team, season, week, grp):
        o = inj[(inj.team == team) & (inj.season == season) & (inj.week == week) & inj.position.isin(DEF[grp])]
        n = 0
        for k in o.k1:
            h = dmaj[(dmaj.team == team) & (dmaj.k1 == k) & ((dmaj.season < season) | ((dmaj.season == season) & (dmaj.week < week)))]
            n += bool(len(h)) and bool(h.maj.iloc[-1])
        return n
    txt = ['Amendment 36 - three non-average angles, DK 2026 lines (weeks 1-12). Over rate per group vs overall.']
    for st in R.TYPES.values():
        L = dk[dk.stat == st][['game_id', 'k1', 'line']].drop_duplicates(['game_id', 'k1'])
        cur = pg.merge(L, on=['game_id', 'k1'])
        cur = cur[cur[st] != cur.line]
        rows = []
        for r in cur.itertuples():
            h = pg[(pg.player_id == r.player_id) & (pg.kick < r.kick)]
            if len(h) < 2:
                continue
            rec = dict(over=float(getattr(r, st) > r.line))
            for N in (4, 6, 8):
                hn = h.tail(N); rec[f'c{N}'] = (hn[st] > r.line).sum() if len(hn) == N else np.nan
            share = 'car_share' if st == 'rushing_yards' else 'tg_share'
            rec['snap'] = h.offense_pct.iloc[-1]; rec['share'] = h[share].iloc[-1]; rec['share_prev'] = h[share].iloc[-2]
            rec['def_out'] = outs(r.opponent_team, r.season, r.week, 'rush' if st == 'rushing_yards' else 'pass')
            rows.append(rec)
        D = pd.DataFrame(rows); base = D.over.mean()
        txt.append(f"\n{st}: n={len(D)}  overall Over {base:.1%}")
        for N in (4, 6, 8):
            c = D[f'c{N}']; sig = np.where(c > N / 2, 1.0, np.where(c < N / 2, 0.0, np.nan)); m = ~np.isnan(sig)
            hit = (sig[m] == D.over.values[m]).mean()
            by = ', '.join(f"{int(k)}/{N}: {v:.0%} ({n})" for k, (v, n) in D.groupby(c).over.agg(['mean', 'size']).iterrows())
            txt.append(f"  (1) cleared line in last {N}: signal hit {hit:.1%} of {m.sum()} (Over signal {np.nanmean(sig):.0%}) | Over rate by count: {by}")
        for col, lab in (('snap', 'snap % last game'), ('share', 'target/carry share last game')):
            q = D[col].quantile([1 / 3, 2 / 3]).values
            g = np.digitize(D[col].fillna(-1), q); g[D[col].isna().values] = -1
            txt.append(f"  (2) {lab}: " + ' | '.join(f"{nm} {D.over[g == i].mean():.1%} ({(g == i).sum()})" for i, nm in ((0, 'low'), (1, 'mid'), (2, 'high'))))
        up = D.share > D.share_prev; dn = D.share < D.share_prev
        txt.append(f"  (2) share ROSE last game: Over {D.over[up].mean():.1%} ({up.sum()}) | FELL: Over {D.over[dn].mean():.1%} ({dn.sum()})")
        txt.append(f"  (3) opponent defenders out: " + ' | '.join(f"{lab} {D.over[m_].mean():.1%} ({m_.sum()})" for lab, m_ in
                   (('0', D.def_out == 0), ('1', D.def_out == 1), ('2+', D.def_out >= 2))))
    open(os.path.join(HERE, 'results', 'props_angles.txt'), 'w').write('\n'.join(txt) + '\n')
    print('\n'.join(txt))


if __name__ == '__main__':
    main()
