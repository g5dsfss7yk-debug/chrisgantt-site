"""Amendment 49 (Chris, Dec 5: "A" - "get off the averages ... pick from your models, not DK's").
How-teams-play matchup model with NO betting line in the model: each team's points vs this opponent from how this offense plays
meeting how this defense defends (last 16 games before the game). Refit every week on earlier games only. DK's closing line is
used only afterwards to choose the side. python core/matchup.py -> core/results/matchup.txt (+ matchup_preds_{league}.pkl)"""
import os, sys, math
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import data, cfb, nfl
from cfb import pval

FEATS = ['mix', 'big', 'sched', 'pace', 'script', 'site']
txt = ['Amendment 49 - how-teams-play matchup model, NO line in the model (core/PROTOCOL.md 49). Closing lines, pushes out.',
       'PASS = 52.4%+ both periods, 100+ each, p < 0.05, AND 52.4%+ last 3 seasons (winner: ROI > 0 in all three).']


def team_game_stats(P):
    """P: plays with game_id, season, wk, off, dfn, db (dropback), ru (run), epa, yds, wp, qtr, sd (score diff, offense view)."""
    P = P.assign(neu=P.wp.between(0.2, 0.8) & (P.qtr <= 3), big=P.yds >= 20, suc=P.epa > 0,
                 lead=(P.sd >= 8) & P.qtr.isin([3, 4]))
    P = P.assign(neu_db=P.neu & P.db, pe=P.epa.where(P.db), re=P.epa.where(P.ru), lead_db=P.lead & P.db)
    agg = dict(neu=('neu', 'sum'), neu_db=('neu_db', 'sum'), pe_s=('pe', 'sum'), pe_n=('pe', 'count'), re_s=('re', 'sum'),
               re_n=('re', 'count'), big=('big', 'sum'), suc=('suc', 'sum'), plays=('epa', 'size'), lead=('lead', 'sum'),
               lead_db=('lead_db', 'sum'))
    O = P.groupby(['game_id', 'off']).agg(season=('season', 'first'), wk=('wk', 'first'), **agg).reset_index().rename(columns={'off': 'team'})
    Dd = P.groupby(['game_id', 'dfn']).agg(season=('season', 'first'), wk=('wk', 'first'), **agg).reset_index().rename(columns={'dfn': 'team'})
    return O, Dd


def rolling_before(T, cols):
    """last 16 games BEFORE each game (shifted), 8+ games; T one row per team-game."""
    T = T.sort_values(['team', 'season', 'wk']).copy()
    g = T.groupby('team')
    R = pd.DataFrame({c: g[c].transform(lambda s: s.rolling(16, min_periods=8).sum().shift(1)) for c in cols}, index=T.index)
    R['games'] = g['plays'].transform(lambda s: s.rolling(16, min_periods=1).count().shift(1))
    R[['game_id', 'team']] = T[['game_id', 'team']]
    return R[R.games >= 8]


def features(P, G):
    """G: games with game_id, season, wk, home, away, neutral, home_score, away_score. -> one row per team-game (offense view)."""
    O, Dd = team_game_stats(P)
    cols = ['neu', 'neu_db', 'pe_s', 'pe_n', 're_s', 're_n', 'big', 'suc', 'plays', 'lead', 'lead_db']
    RO, RD = rolling_before(O, cols), rolling_before(Dd, cols)
    o = pd.DataFrame({'game_id': RO.game_id, 'team': RO.team, 'o_pr': RO.neu_db / RO.neu.where(RO.neu > 0),
                      'o_pe': RO.pe_s / RO.pe_n, 'o_re': RO.re_s / RO.re_n, 'o_big': RO.big / RO.plays, 'o_suc': RO.suc / RO.plays,
                      'o_pace': RO.plays / RO.games, 'o_lead': RO.lead_db / RO.lead.where(RO.lead >= 20)})
    d = pd.DataFrame({'game_id': RD.game_id, 'opp': RD.team, 'd_pe': RD.pe_s / RD.pe_n, 'd_re': RD.re_s / RD.re_n,
                      'd_big': RD.big / RD.plays, 'd_suc': RD.suc / RD.plays, 'd_pace': RD.plays / RD.games})
    rows = []
    for side, tcol, ocol, pts in (('home', 'home', 'away', 'home_score'), ('away', 'away', 'home', 'away_score')):
        x = G[['game_id', 'season', 'wk', tcol, ocol, 'neutral', pts]].rename(columns={tcol: 'team', ocol: 'opp', pts: 'pts'})
        x['site'] = np.where(x.neutral, 0, 1 if side == 'home' else -1); x['side'] = side
        rows.append(x)
    X = pd.concat(rows, ignore_index=True).merge(o, on=['game_id', 'team']).merge(d, on=['game_id', 'opp'])
    X['mix'] = X.o_pr * (X.o_pe + X.d_pe) + (1 - X.o_pr) * (X.o_re + X.d_re)
    X['big'] = X.o_big + X.d_big; X['sched'] = X.o_suc + X.d_suc; X['pace'] = X.o_pace + X.d_pace
    X['script'] = X.o_lead.fillna(X.groupby(['season', 'wk']).o_lead.transform('mean'))
    return X.dropna(subset=FEATS)


def walk(X):
    """refit every week on all EARLIER weeks; predict this week. Returns per-game predictions."""
    X = X.copy()
    sl = X[['season', 'wk']].drop_duplicates().sort_values(['season', 'wk']).reset_index(drop=True); sl['i'] = range(len(sl))
    X = X.merge(sl, on=['season', 'wk'])
    out = []
    for i in sl.i:
        tr = X[(X.i < i) & X.pts.notna()]
        te = X[X.i == i]
        if len(tr) < 500 or te.empty:
            continue
        A = np.c_[np.ones(len(tr)), tr[FEATS].values]
        b = np.linalg.lstsq(A, tr.pts.values, rcond=None)[0]
        fit = pd.Series(A @ b, tr.index)
        h, a = tr[tr.side == 'home'].set_index('game_id'), tr[tr.side == 'away'].set_index('game_id')
        j = h.index.intersection(a.index)
        sd = float(np.std((h.pts[j] - a.pts[j]) - (fit[tr.side == 'home'].values[h.index.get_indexer(j)] -
                                                       fit[tr.side == 'away'].values[a.index.get_indexer(j)])))
        te = te.assign(pred=np.c_[np.ones(len(te)), te[FEATS].values] @ b, sd=sd)
        out.append(te)
    Y = pd.concat(out)
    h = Y[Y.side == 'home'].set_index('game_id'); a = Y[Y.side == 'away'].set_index('game_id')
    j = h.index.intersection(a.index)
    return pd.DataFrame({'pm': h.pred[j] - a.pred[j], 'pt': h.pred[j] + a.pred[j], 'sd': h.sd[j],
                         'home_pts_pred': h.pred[j], 'away_pts_pred': a.pred[j]}, index=j).reset_index()


def be(ml):
    return np.where(ml < 0, -ml / (-ml + 100), 100 / (ml + 100))


def grade(F, P3, label):
    """F: game_id, season, pm, pt, sd, hs, as_, hline (home spread, negative = home favored), tline, hml, aml."""
    txt.append(f'\n{label}: {len(F)} games with a prediction and a closing line')
    F = F.copy()
    margin, total = F.hs - F.as_, F.hs + F.as_
    sp_edge = F.pm - (-F.hline); sres = np.where(sp_edge > 0, margin + F.hline, -(margin + F.hline))
    t_edge = F.pt - F.tline; tres = np.where(t_edge > 0, total - F.tline, F.tline - total)
    oks = []
    for nm, edge, res, kind in (('spread', sp_edge, sres, 's'), ('total', t_edge, tres, 't')):
        for thr in (0, 2, 4):
            m = (edge.abs() >= thr) & edge.notna() & (res != 0)
            out = []
            for a, b in P3:
                k = m & F.season.between(a, b)
                out.append((int((res[k] > 0).sum()), int(k.sum())))
            pv = pval(out[0][0] + out[1][0], out[0][1] + out[1][1])
            ok = all(n >= 100 and w / n >= .524 for w, n in out[:2]) and pv < .05 and out[2][1] > 0 and out[2][0] / out[2][1] >= .524
            oks.append(ok)
            if kind == 't':
                sh = f"Overs {(t_edge[m] > 0).mean():.0%}"
            else:
                fav_home = F.hline < 0
                pick_home = sp_edge > 0
                sh = f"favorites {(pick_home[m] == fav_home[m]).mean():.0%}, home {pick_home[m].mean():.0%}"
            txt.append(f"  {nm:6s} edge {thr}+  " + ' | '.join(f"{a}-{str(b)[2:]} {w / max(n, 1):.1%} of {n}" for (a, b), (w, n) in zip(P3, out))
                       + f" | p={pv:.3f} | {sh} | {'PASSES' if ok else 'fails'}")
            if thr == 0:
                yrs = range(P3[0][0], P3[1][1] + 1)
                txt.append('      by season: ' + ' | '.join(f"{y} {(res[m & (F.season == y)] > 0).mean():.0%}/{int((m & (F.season == y)).sum())}"
                                                       for y in yrs if (m & (F.season == y)).any()))
    # winner: model chance beats the moneyline break-even by 3+ pts
    ph = 0.5 * (1 + np.vectorize(math.erf)(F.pm / (F.sd * math.sqrt(2))))
    okm = F.hml.notna() & F.aml.notna() & (F.hml != 0) & (F.aml != 0)
    vh, va = ph - be(F.hml.fillna(-110)), (1 - ph) - be(F.aml.fillna(-110))
    bh, ba = okm & (vh >= .03), okm & (va >= .03) & ~(vh >= .03)
    prof = np.where(bh, np.where(margin > 0, np.where(F.hml > 0, F.hml / 100, 100 / -F.hml), -1.0),
                    np.where(ba, np.where(margin < 0, np.where(F.aml > 0, F.aml / 100, 100 / -F.aml), -1.0), np.nan))
    prof = pd.Series(prof, F.index)
    ro = []
    for a, b in P3:
        k = prof.notna() & F.season.between(a, b)
        ro.append((float(prof[k].mean()) if k.any() else float('nan'), int(k.sum())))
    okw = all(n >= 100 and r > 0 for r, n in ro)
    oks.append(okw)
    txt.append('  winner 3%+ value  ' + ' | '.join(f"{a}-{str(b)[2:]} ROI {r:+.1%} of {n}" for (a, b), (r, n) in zip(P3, ro))
               + f" | {'PASSES' if okw else 'fails'}")
    sq = lambda e: float(np.mean(e ** 2))
    txt.append(f"  accuracy: margin squared error {sq(margin - F.pm):.1f} (closing line {sq(margin + F.hline):.1f}); "
               f"total squared error {sq(total - F.pt):.1f} (closing line {sq(total - F.tline):.1f})")
    return oks


def college():
    pb = data.cfb_pbp(range(2014, 2027))
    db = (pb['pass'] == 1) | (pb.sack == 1); ru = (pb.rush == 1) & ~db
    pb = pb[(db | ru) & pb.pos_team.notna() & pb.def_pos_team.notna() & pb.EPA.notna()].copy()
    db, ru = db[pb.index], ru[pb.index]
    P = pd.DataFrame({'game_id': pb.game_id, 'season': pb.season, 'wk': np.where(pb.season_type == 'postseason', 99, pb.week),
                      'off': pb.pos_team, 'dfn': pb.def_pos_team, 'db': db.values, 'ru': ru.values, 'epa': pb.EPA,
                      'yds': pb.yards_gained, 'wp': pb.wp_before, 'qtr': pb.period, 'sd': pb.pos_team_score - pb.def_pos_team_score})
    gm = pb.groupby('game_id').agg(season=('season', 'first'), week=('week', 'first'), st=('season_type', 'first'), home=('home', 'first'),
                                   away=('away', 'first'), neutral=('neutral_site', 'first')).reset_index()
    gm['wk'] = np.where(gm.st == 'postseason', 99, gm.week); gm['neutral'] = gm.neutral.fillna(False).astype(bool)
    L = cfb.lines(range(2014, 2027))
    G = gm.merge(L[['game_id', 'home_score', 'away_score']], on='game_id', how='left')
    X = features(P, G)
    Y = walk(X)
    F = Y.merge(gm[['game_id', 'season']], on='game_id').merge(L, on='game_id')
    late = F.season >= 2023
    F = F.assign(hs=F.home_score, as_=F.away_score, hline=np.where(late, F.spread_dk, F.spread_med),
                 tline=np.where(late, F.total_dk, F.total_med), hml=np.where(late, F.hml_dk, F.hml_med), aml=np.where(late, F.aml_dk, F.aml_med))
    F = F[F.season.between(2017, 2026) & F.hs.notna() & F.hline.notna() & F.tline.notna()]
    F.to_pickle(os.path.join(data.DATA, 'cfb', 'matchup_preds.pkl'))
    return grade(F, ((2017, 2022), (2023, 2026), (2024, 2026)), 'COLLEGE (EARLY median close, LATE DK close)')


def pro():
    p = pd.concat([pd.read_parquet(os.path.join(data.DATA, 'nfl', f'style_pbp_{y}.parquet')) for y in range(2010, 2027)], ignore_index=True)
    p = p[((p['pass'] == 1) | (p.rush == 1)) & (p.two_point_attempt != 1) & p.posteam.notna() & p.defteam.notna() & p.epa.notna()]
    db = p.qb_dropback == 1; ru = (p.rush == 1) & ~db
    P = pd.DataFrame({'game_id': p.game_id, 'season': p.season, 'wk': p.week, 'off': p.posteam, 'dfn': p.defteam, 'db': db, 'ru': ru,
                      'epa': p.epa, 'yds': p.yards_gained, 'wp': p.wp, 'qtr': p.qtr, 'sd': p.score_differential})
    s = nfl.schedule()
    s = s[s.season.between(2010, 2026)]
    G = pd.DataFrame({'game_id': s.game_id, 'season': s.season, 'wk': s.week, 'home': s.home_team, 'away': s.away_team,
                      'neutral': s.location.eq('Neutral'), 'home_score': s.home_score, 'away_score': s.away_score})
    X = features(P, G)
    Y = walk(X)
    F = Y.merge(s, on='game_id')
    F = F.assign(hs=F.home_score, as_=F.away_score, hline=-F.spread_line, tline=F.total_line, hml=F.home_moneyline, aml=F.away_moneyline)
    F = F[F.season.between(2012, 2026) & F.hs.notna() & F.hline.notna() & F.tline.notna()]
    F.to_pickle(os.path.join(data.DATA, 'nfl', 'matchup_preds.pkl'))
    return grade(F, ((2012, 2017), (2018, 2026), (2024, 2026)), 'NFL (nflverse close)')


if __name__ == '__main__':
    ok = college() + pro()
    txt.append(f"\nSUMMARY: {sum(ok)} of {len(ok)} bet lines pass.")
    open(os.path.join(HERE, 'results', 'matchup.txt'), 'w').write('\n'.join(txt) + '\n')
    print('\n'.join(txt))
