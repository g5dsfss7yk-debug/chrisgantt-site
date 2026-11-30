"""Grade core/picks/props_log.csv from ESPN box scores (final games only) and print the record.
python core/props_grade.py --date 2026-11-29 [--week 12]
A player with no line in the box score is graded 0 only if his team's box exists AND he has any box line in the game;
otherwise 'dnp' (DK voids a leg for a player who does not play)."""
import os, sys, json, argparse, urllib.request
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__))
LOG = os.path.join(HERE, 'picks', 'props_log.csv')
S = 'https://site.api.espn.com/apis/site/v2/sports/football/nfl'
ESPN2NFLV = {'LAR': 'LA', 'WSH': 'WAS', 'JAC': 'JAX'}
CAT = {'passing_yards': ('passing', 'YDS'), 'rushing_yards': ('rushing', 'YDS'), 'receiving_yards': ('receiving', 'YDS'), 'receptions': ('receiving', 'REC')}


def boxes(week):
    sb = json.load(urllib.request.urlopen(f'{S}/scoreboard?week={week}&seasontype=2', timeout=30))
    out = {}
    for e in sb['events']:
        c = e['competitions'][0]
        if not c['status']['type'].get('completed'):
            continue
        tm = {x['homeAway']: ESPN2NFLV.get(x['team']['abbreviation'], x['team']['abbreviation']) for x in c['competitors']}
        sm = json.load(urllib.request.urlopen(f'{S}/summary?event={e["id"]}', timeout=30))
        b, td, seen = {}, {}, set()
        for t in sm['boxscore'].get('players', []):
            for g in t['statistics']:
                for a in g['athletes']:
                    n = a['athlete']['displayName']; d = dict(zip(g['labels'], a['stats'])); b[(n, g['name'])] = d; seen.add(n)
                    if g['name'] in ('rushing', 'receiving'):
                        td[n] = td.get(n, 0) + int(d.get('TD', '0') or 0)
        out[f"{tm['away']}@{tm['home']}"] = (b, td, seen)
    return out


def main(day, week):
    L = pd.read_csv(LOG, dtype={'result': object})
    B = boxes(week)
    m = L.logged_at.astype(str).str.startswith(day) & L.game.isin(B)
    for i, r in L[m].iterrows():
        b, td, seen = B[r.game]
        if r.stat == 'anytime_td':
            res = ('win' if td.get(r.player, 0) > 0 else 'loss') if r.player in seen else 'dnp'
        else:
            cat, lab = CAT[r.stat]; s = b.get((r.player, cat))
            if s is None and r.player not in seen:
                res = 'dnp'
            else:
                v = float(s[lab]) if s else 0.0
                res = 'push' if v == r.line else ('win' if (v > r.line) == (r.side == 'Over') else 'loss')
        L.loc[i, 'result'] = res
    L.to_csv(LOG, index=False)
    g = L[m & L.result.isin(['win', 'loss'])].copy()
    g['excl'] = g.get('exclude', pd.Series('', index=g.index)).fillna('').ne('')
    rec = lambda x: f"{(x == 'win').sum()}-{(x == 'loss').sum()} ({(x == 'win').mean():.0%})" if len(x) else '-'
    for lab_, x in (('COUNTED (clean, not excluded)', g[~g.excl & g.nv.astype(str).eq('False')]), ('EXCLUDED afternoon (my rule mistakes)', g[g.excl])):
        print(f"{lab_}: {len(x)} graded props")
        print(f"   PROP PLAYS {rec(x[x.play.astype(str) == 'True'].result)} | all O/U lines {rec(x[x.stat != 'anytime_td'].result)}"
              f" | Overs {rec(x[(x.stat != 'anytime_td') & (x.side == 'Over')].result)} | Unders {rec(x[x.side == 'Under'].result)}"
              f" | anytime TD Yes {rec(x[x.stat == 'anytime_td'].result)}")
        ou = x[x.stat != 'anytime_td']
        for lo, hi in ((0.5, 0.55), (0.55, 0.6), (0.6, 0.65), (0.65, 1.0)):
            s = ou[(ou.chance >= lo) & (ou.chance < hi)]
            if len(s):
                print(f"   model {lo:.0%}-{min(hi, 1):.0%}: {rec(s.result)}  (model said {s.chance.mean():.0%})")
        t = x[x.stat == 'anytime_td']
        if len(t):
            print(f"   anytime TD: hit {(t.result == 'win').mean():.0%} of {len(t)}, model said {t.chance.mean():.0%}")


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--date', required=True); ap.add_argument('--week', type=int, required=True)
    a = ap.parse_args(); main(a.date, a.week)
