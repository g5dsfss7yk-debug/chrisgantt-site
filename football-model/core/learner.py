"""Amendment 50 (Chris, Dec 6: "innovation and a model that learns"; approved defaults; "include NFL").
A learning model of DK's MISTAKES: target = result minus DK's closing number. Inputs = each team's last 8 games, each game kept
as its own slot (no averaging). Gradient-boosted trees, retrained every week on earlier weeks only.
python core/learner.py [nfl|cfb|both] -> core/results/learner.txt"""
import os, sys, math, warnings
import numpy as np, pandas as pd
import lightgbm as lgb
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import data, cfb, nfl
from cfb import pval
warnings.filterwarnings('ignore')

NLAG, THR = 8, 3.0
PER = ['pf', 'pa', 'ats', 'ou', 'site', 'o_epa', 'o_suc', 'o_big', 'plays', 'neu_pass', 'lead_run', 'd_epa', 'd_suc', 'd_big']
PARAMS = dict(n_estimators=300, learning_rate=0.03, num_leaves=15, min_child_samples=50, colsample_bytree=0.5, subsample=0.8,
              subsample_freq=1, random_state=1, verbose=-1, n_jobs=4)
txt = ["Amendment 50 - learning model of DK's mistakes (core/PROTOCOL.md 50). Last 8 games per team, each game its own input;",
       'LightGBM retrained every week on earlier weeks only. Bet when the predicted DK miss is 3+ pts. Pushes out.',
       'PASS = 52.4%+ both periods, 100+ each, p < 0.05, AND 52.4%+ last 3 seasons.']


def team_stats(P):
    """P: game_id, off, dfn, db, ru, epa, yds, wp, qtr, sd -> per team-game offense and defense numbers (that game only)."""
    P = P.assign(suc=P.epa > 0, big=P.yds >= 20, neu=P.wp.between(0.2, 0.8) & (P.qtr <= 3), lead=(P.sd >= 8) & P.qtr.isin([3, 4]))
    P = P.assign(neu_db=P.neu & P.db, lead_ru=P.lead & P.ru)
    O = P.groupby(['game_id', 'off']).agg(o_epa=('epa', 'mean'), o_suc=('suc', 'mean'), o_big=('big', 'mean'), plays=('epa', 'size'),
                                          neu=('neu', 'sum'), neu_db=('neu_db', 'sum'), lead=('lead', 'sum'), lead_ru=('lead_ru', 'sum')).reset_index()
    O['neu_pass'] = O.neu_db / O.neu.where(O.neu > 0)
    O['lead_run'] = O.lead_ru / O.lead.where(O.lead >= 5)
    Dd = P.groupby(['game_id', 'dfn']).agg(d_epa=('epa', 'mean'), d_suc=('suc', 'mean'), d_big=('big', 'mean')).reset_index()
    return O.rename(columns={'off': 'team'})[['game_id', 'team', 'o_epa', 'o_suc', 'o_big', 'plays', 'neu_pass', 'lead_run']], \
        Dd.rename(columns={'dfn': 'team'})


def build(P, G):
    """G: game_id, season, wk, order, home, away, neutral, hs, as_, hline (home spread, - = home favored), tline.
    -> one row per game: both teams' last 8 games as separate slots + this game's line; targets ys, yt."""
    O, Dd = team_stats(P)
    rows = []
    for side in ('home', 'away'):
        t, o = (G.home, G.away) if side == 'home' else (G.away, G.home)
        sgn = 1 if side == 'home' else -1
        pf, pa = (G.hs, G.as_) if side == 'home' else (G.as_, G.hs)
        rows.append(pd.DataFrame({'game_id': G.game_id, 'order': G.order, 'team': t, 'pf': pf, 'pa': pa,
                                  'ats': (pf - pa) + sgn * G.hline, 'ou': G.hs + G.as_ - G.tline,
                                  'site': np.where(G.neutral, 0, sgn)}))
    T = pd.concat(rows, ignore_index=True).merge(O, on=['game_id', 'team'], how='left').merge(Dd, on=['game_id', 'team'], how='left')
    T = T.sort_values(['team', 'order']).reset_index(drop=True)
    g = T.groupby('team')
    T['n_prior'] = g.cumcount()
    lag = {f'{c}_{k}': g[c].shift(k) for k in range(1, NLAG + 1) for c in PER}
    L = pd.concat([T[['game_id', 'team', 'n_prior']], pd.DataFrame(lag)], axis=1)
    L = L[L.n_prior >= NLAG].drop(columns='n_prior')
    X = G.merge(L.add_prefix('h_').rename(columns={'h_game_id': 'game_id', 'h_team': 'home'}), on=['game_id', 'home'])
    X = X.merge(L.add_prefix('a_').rename(columns={'a_game_id': 'game_id', 'a_team': 'away'}), on=['game_id', 'away'])
    X['neu'] = X.neutral.astype(float)
    X['ys'] = (X.hs - X.as_) + X.hline
    X['yt'] = X.hs + X.as_ - X.tline
    return X


def walk(X, first_season):
    feats = ['hline', 'tline', 'neu'] + [c for c in X.columns if c.startswith(('h_', 'a_'))]
    sl = X[['season', 'wk']].drop_duplicates().sort_values(['season', 'wk']).reset_index(drop=True); sl['i'] = range(len(sl))
    X = X.merge(sl, on=['season', 'wk'])
    out, imp = [], None
    for i in sl[sl.season >= first_season].i:
        te = X[X.i == i]
        tr = X[(X.i < i) & X.ys.notna() & X.yt.notna()]
        if te.empty or len(tr) < 1000:
            continue
        ms = lgb.LGBMRegressor(**PARAMS).fit(tr[feats], tr.ys)
        mt = lgb.LGBMRegressor(**PARAMS).fit(tr[feats], tr.yt)
        out.append(te[['game_id']].assign(ps=ms.predict(te[feats]), pt=mt.predict(te[feats])))
        imp = (ms, mt)
    Y = pd.concat(out)
    tops = []
    for nm, m in zip(('spread', 'total'), imp):
        s = pd.Series(m.booster_.feature_importance('gain'), feats).sort_values(ascending=False)
        tops.append(f"  top inputs ({nm}, last fit): " + ', '.join(f"{k} {v / s.sum():.0%}" for k, v in s.head(8).items()))
    return Y, tops


def grade(F, P3, label, tops):
    """F: season, hs, as_, ps/pt (predicted DK miss vs the model's line hline/tline), grade lines ghline/gtline."""
    txt.append(f'\n{label}: {len(F)} games predicted')
    margin, total = F.hs - F.as_, F.hs + F.as_
    s_edge = (-F.hline + F.ps) + F.ghline            # model margin vs the grading line
    t_edge = (F.tline + F.pt) - F.gtline
    sres = np.where(s_edge > 0, margin + F.ghline, -(margin + F.ghline))
    tres = np.where(t_edge > 0, total - F.gtline, F.gtline - total)
    oks = []
    for nm, edge, res in (('spread', s_edge, sres), ('total', t_edge, tres)):
        for thr in (THR, 0.0):
            m = (edge.abs() >= thr) & edge.notna() & F.ghline.notna() & F.gtline.notna() & (res != 0)
            out = []
            for a, b in P3:
                k = m & F.season.between(a, b)
                out.append((int((res[k] > 0).sum()), int(k.sum())))
            pv = pval(out[0][0] + out[1][0], out[0][1] + out[1][1])
            ok = all(n >= 100 and w / n >= .524 for w, n in out[:2]) and pv < .05 and out[2][1] > 0 and out[2][0] / out[2][1] >= .524
            if thr == THR:
                oks.append(ok)
            if nm == 'total':
                sh = f"Overs {(edge[m] > 0).mean():.0%}"
            else:
                ph = edge[m] > 0
                sh = f"favorites {(ph == (F.ghline[m] < 0)).mean():.0%}, home {ph.mean():.0%}"
            tag = ('PASSES' if ok else 'fails') if thr == THR else 'reference only'
            txt.append(f"  {nm:6s} {'3+' if thr == THR else '0+'}  " + ' | '.join(f"{a}-{str(b)[2:]} {w / max(n, 1):.1%} of {n}"
                       for (a, b), (w, n) in zip(P3, out)) + f" | p={pv:.3f} | {sh} | {tag}")
            if thr == THR:
                txt.append('      by season: ' + ' | '.join(f"{y} {(res[m & (F.season == y)] > 0).mean():.0%}/{int((m & (F.season == y)).sum())}"
                                                       for y in range(P3[0][0], P3[1][1] + 1) if (m & (F.season == y)).any()))
    txt.extend(tops)
    return oks


def run_nfl():
    p = pd.concat([pd.read_parquet(os.path.join(data.DATA, 'nfl', f'style_pbp_{y}.parquet')) for y in range(2010, 2027)], ignore_index=True)
    p = p[((p['pass'] == 1) | (p.rush == 1)) & (p.two_point_attempt != 1) & p.posteam.notna() & p.defteam.notna() & p.epa.notna()]
    db = p.qb_dropback == 1
    P = pd.DataFrame({'game_id': p.game_id, 'off': p.posteam, 'dfn': p.defteam, 'db': db, 'ru': (p.rush == 1) & ~db, 'epa': p.epa,
                      'yds': p.yards_gained, 'wp': p.wp, 'qtr': p.qtr, 'sd': p.score_differential})
    s = nfl.schedule(); s = s[s.season.between(2010, 2026) & s.spread_line.notna() & s.total_line.notna()]
    G = pd.DataFrame({'game_id': s.game_id, 'season': s.season, 'wk': s.week, 'order': s.season * 100 + s.week, 'home': s.home_team,
                      'away': s.away_team, 'neutral': s.location.eq('Neutral'), 'hs': s.home_score, 'as_': s.away_score,
                      'hline': -s.spread_line, 'tline': s.total_line})
    X = build(P, G)
    Y, tops = walk(X, 2012)
    F = X.merge(Y, on='game_id')
    F = F[F.hs.notna()].assign(ghline=lambda d: d.hline, gtline=lambda d: d.tline)
    F.to_pickle(os.path.join(data.DATA, 'nfl', 'learner_preds.pkl'))
    return grade(F, ((2012, 2017), (2018, 2026), (2024, 2026)), 'NFL (nflverse closing lines)', tops)


def run_cfb():
    pb = data.cfb_pbp(range(2014, 2027))
    db = (pb['pass'] == 1) | (pb.sack == 1); ru = (pb.rush == 1) & ~db
    k = (db | ru) & pb.pos_team.notna() & pb.def_pos_team.notna() & pb.EPA.notna()
    pb, db, ru = pb[k], db[k], ru[k]
    P = pd.DataFrame({'game_id': pb.game_id, 'off': pb.pos_team, 'dfn': pb.def_pos_team, 'db': db, 'ru': ru, 'epa': pb.EPA,
                      'yds': pb.yards_gained, 'wp': pb.wp_before, 'qtr': pb.period, 'sd': pb.pos_team_score - pb.def_pos_team_score})
    gm = pb.groupby('game_id').agg(season=('season', 'first'), week=('week', 'first'), st=('season_type', 'first'), date=('start_date', 'first'),
                                   home=('home', 'first'), away=('away', 'first'), neutral=('neutral_site', 'first')).reset_index()
    gm['wk'] = np.where(gm.st == 'postseason', 99, gm.week)
    gm['order'] = pd.to_datetime(gm.date, utc=True).astype('int64')
    gm['neutral'] = gm.neutral.fillna(False).astype(bool)
    L = cfb.lines(range(2014, 2027))
    G = gm.merge(L, on='game_id', how='left')
    G = G.assign(hs=G.home_score, as_=G.away_score, hline=G.spread_dk.fillna(G.spread_med), tline=G.total_dk.fillna(G.total_med))
    X = build(P, G[['game_id', 'season', 'wk', 'order', 'home', 'away', 'neutral', 'hs', 'as_', 'hline', 'tline']])
    X = X.merge(L[['game_id', 'spread_med', 'total_med', 'spread_dk', 'total_dk']], on='game_id', how='left')
    Y, tops = walk(X[X.hline.notna() & X.tline.notna() | X.ys.isna()], 2017)
    F = X.merge(Y, on='game_id')
    late = F.season >= 2023
    F = F[F.hs.notna() & F.hline.notna() & F.tline.notna()].copy()
    late = F.season >= 2023
    F['ghline'] = np.where(late, F.spread_dk, F.spread_med); F['gtline'] = np.where(late, F.total_dk, F.total_med)
    F.to_pickle(os.path.join(data.DATA, 'cfb', 'learner_preds.pkl'))
    return grade(F, ((2017, 2022), (2023, 2026), (2024, 2026)), 'COLLEGE (EARLY median close / LATE DK close)', tops)


if __name__ == '__main__':
    which = sys.argv[1] if len(sys.argv) > 1 else 'both'
    ok = (run_nfl() if which in ('nfl', 'both') else []) + (run_cfb() if which in ('cfb', 'both') else [])
    txt.append(f"\nSUMMARY: {sum(ok)} of {len(ok)} bet lines pass.")
    open(os.path.join(HERE, 'results', f'learner{"" if which == "both" else "_" + which}.txt'), 'w').write('\n'.join(txt) + '\n')
    print('\n'.join(txt))
