"""Defense panel + defense-first live model (core/PROTOCOL.md amendment 28). Used by card_cfb.py and card_nfl.py."""
import numpy as np, pandas as pd

K_MARGIN, K_TOTAL = 3.0, 2.0
METRICS = [('pass D', 'pass_epa', -1), ('run D', 'rush_epa', -1), ('pass rush', 'sack_rate', 1),
           ('takeaways', 'turnovers', 1), ('big plays allowed', 'explosive', -1), ('success allowed', 'success', -1)]


def build(R, teams):
    """R = ratings dict {stat: (mu, off, dfn, home)}; teams = the teams to rank among. Returns per-team table."""
    t = pd.Index([x for x in teams if x in R['pass_epa'][2].index])
    D = pd.DataFrame(index=t)
    for lab, s, sign in METRICS:
        D[lab] = sign * R[s][2].reindex(t)
    Z = (D - D.mean()) / D.std(ddof=0)
    comp = Z.mean(axis=1); D['composite'] = (comp - comp.mean()) / comp.std(ddof=0)
    R_ = D.rank(ascending=False, method='min')                       # 1 = best defense
    O = pd.DataFrame(index=t)
    O['sacks taken'] = R['sack_rate'][1].reindex(t)                  # higher = worse protection
    O['giveaways'] = R['turnovers'][1].reindex(t)                    # higher = more giveaways
    O['run O'] = R['rush_epa'][1].reindex(t)                         # higher = better run offense
    return D, R_, O


def panel(team, opp, D, Rk, O):
    n = len(D)
    lines = [f"DEFENSE {team}: " + ', '.join(f"{lab} {int(Rk.loc[team, lab])}" for lab, _, _ in METRICS) +
             f" | composite {D.loc[team, 'composite']:+.2f} (rank {int(Rk.loc[team, 'composite'])} of {n})"]
    q = lambda col, frame, top: frame[col].quantile(0.75 if top else 0.25)
    flags = []
    if D.loc[team, 'pass rush'] >= q('pass rush', D, True) and O.loc[opp, 'sacks taken'] >= q('sacks taken', O, True):
        flags.append(f'PASS-RUSH MISMATCH: {team} pass rush (top 25%) vs {opp} line that gives up sacks (worst 25%)')
    if D.loc[team, 'takeaways'] >= q('takeaways', D, True) and O.loc[opp, 'giveaways'] >= q('giveaways', O, True):
        flags.append(f'TURNOVER MISMATCH: {team} takeaways (top 25%) vs {opp} giveaways (worst 25%)')
    if D.loc[team, 'run D'] >= q('run D', D, True) and O.loc[opp, 'run O'] <= q('run O', O, False):
        flags.append(f'RUN-D MISMATCH: {team} run defense (top 25%) vs {opp} run offense (worst 25%)')
    return lines + flags


def defense_first(home, away, line_margin, line_total, D):
    """line_margin = home margin implied by the DK spread; returns (margin, total)."""
    ch, ca = D.loc[home, 'composite'], D.loc[away, 'composite']
    return line_margin + K_MARGIN * (ch - ca), line_total - K_TOTAL * (ch + ca)


L3 = [('pass D', 'pass_epa', -1), ('run D', 'rush_epa', -1), ('pass rush', 'sack_rate', 1), ('takeaways', 'turnovers', 1),
      ('big plays allowed', 'explosive', -1)]


def last3(tg, teams, season):
    """Each defense's last 3 games this season (raw, not opponent-adjusted). tg = team-games (offense rows with defteam)."""
    x = tg[tg.season == season].copy()
    datecol = 'date' if 'date' in x else 'week'
    x = x.sort_values(datecol)
    x = x.groupby('defteam').tail(3)
    agg = x.groupby('defteam').agg(pass_epa=('pass_epa', 'mean'), rush_epa=('rush_epa', 'mean'), sack_rate=('sack_rate', 'mean'),
                                   turnovers=('turnovers', 'mean'), explosive=('explosive', 'mean'), n=('turnovers', 'size'))
    t = pd.Index([z for z in teams if z in agg.index])
    a = agg.reindex(t)
    S = pd.DataFrame(index=t)
    for lab, s, sign in L3:
        S[lab] = sign * a[s]
    Z = (S - S.mean()) / S.std(ddof=0)
    S['composite'] = Z.mean(axis=1)
    Rk = S.rank(ascending=False, method='min')
    return a, Rk


def panel_last3(team, A3, R3, Rk_season, gap):
    if team not in A3.index:
        return []
    a, r = A3.loc[team], R3.loc[team]
    n = len(A3)
    line = (f"  last {int(a.n)} games: pass EPA allowed {a.pass_epa:+.2f} (rank {int(r['pass D'])}), rush EPA allowed {a.rush_epa:+.2f} "
            f"(rank {int(r['run D'])}), sacks on {a.sack_rate:.0%} of dropbacks (rank {int(r['pass rush'])}), takeaways {a.turnovers:.1f}/game "
            f"(rank {int(r['takeaways'])}), big plays {a.explosive:.0%} (rank {int(r['big plays allowed'])}) | last-3 rank {int(r['composite'])} of {n}")
    out = [line]
    if team in Rk_season.index:
        d = int(Rk_season.loc[team, 'composite']) - int(r['composite'])
        if d >= gap:
            out.append(f"  TREND: {team} defense IMPROVING (season rank {int(Rk_season.loc[team, 'composite'])} -> last 3 rank {int(r['composite'])})")
        elif d <= -gap:
            out.append(f"  TREND: {team} defense SLIPPING (season rank {int(Rk_season.loc[team, 'composite'])} -> last 3 rank {int(r['composite'])})")
    return out
