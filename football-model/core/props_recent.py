"""Amendment 34 test (Chris, Dec 1): props model refit on recent seasons and only players sportsbooks post props for.
python core/props_recent.py  -> core/results/props_recent.txt
A) ESPN BET list: fit on 2024 player-games that had an ESPN BET prop for that stat.
B) Today's DK list: fit on 2023-24 player-games of players DK posted that prop for in 2026.
CURRENT) the card's model (2014-19 fit, all players).
Checked on REAL lines: 2025 ESPN BET and 2026 DK (props lists fetched from ESPN, cached in data/core/nfl/)."""
import os, sys, json, urllib.request, warnings
from concurrent.futures import ThreadPoolExecutor
import numpy as np, pandas as pd
warnings.filterwarnings('ignore')
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import props_nfl as P, data

CORE = 'https://sports.core.api.espn.com/v2/sports/football/leagues/nfl'
TYPES = {'Total Passing Yards (incl. overtime)': 'passing_yards', 'Total Rushing Yards (incl. overtime)': 'rushing_yards',
         'Total Receiving Yards (incl. overtime)': 'receiving_yards', 'Total Receptions (incl. overtime)': 'receptions'}
CACHE = os.path.join(data.DATA, 'nfl')


def get(url):
    for _ in range(3):
        try:
            return json.load(urllib.request.urlopen(url.replace('http://', 'https://'), timeout=30))
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return None
        except Exception:
            pass
    return None


def fetch_list(season, provider, max_week=18, tag=''):
    p = os.path.join(CACHE, f'propslist_{provider}_{season}{tag}.parquet')
    if os.path.exists(p):
        return pd.read_parquet(p)
    g = pd.read_csv(os.path.join(CACHE, 'games.csv'))
    g = g[(g.season == season) & (g.game_type == 'REG') & g.result.notna() & (g.week <= max_week)]

    def one(row):
        out = []
        for page in range(1, 6):
            d = get(f"{CORE}/events/{int(row.espn)}/competitions/{int(row.espn)}/odds/{provider}/propBets?limit=1000&page={page}")
            if not d:
                break
            for it in d.get('items', []):
                st = TYPES.get(it['type']['name'])
                if st and 'athlete' in it and it.get('current', {}).get('target'):
                    out.append(dict(game_id=row.game_id, season=season, week=row.week, stat=st,
                                    athlete=it['athlete']['$ref'].split('/athletes/')[1].split('?')[0],
                                    ref=it['athlete']['$ref'], line=float(it['current']['target']['value']),
                                    open=float(it.get('open', {}).get('target', {}).get('value', np.nan))))
            if page >= d.get('pageCount', 1):
                break
        return out
    with ThreadPoolExecutor(16) as tp:
        rows = [r for rs in tp.map(one, g.itertuples()) for r in rs]
    L = pd.DataFrame(rows).drop_duplicates(['game_id', 'stat', 'athlete'])
    names_p = os.path.join(CACHE, 'espn_athletes.json')
    names = json.load(open(names_p)) if os.path.exists(names_p) else {}
    need = L.drop_duplicates('athlete')
    need = need[~need.athlete.isin(names)]
    with ThreadPoolExecutor(16) as tp:
        got = list(tp.map(lambda r: (r, (get(r) or {}).get('displayName', '')), need.ref))
    for (r, n), a in zip(got, need.athlete):
        names[a] = n
    json.dump(names, open(names_p, 'w'))
    L['name'] = L.athlete.map(names)
    L['k1'] = L.name.map(lambda s: ' '.join(P.toks(s)))
    L = L.drop(columns='ref')
    L.to_parquet(p, index=False)
    return L


def fit_rows(e, stat):
    A = e.base.values[:, None] * np.column_stack([np.ones(len(e))] + [e[a].values for a in P.ADJ])
    b, *_ = np.linalg.lstsq(A, e[stat].values, rcond=None)
    pred = np.maximum(A @ b, 0.05 * e.base.values)
    q = np.quantile(pred, [1 / 3, 2 / 3]); tb = np.digitize(pred, q)
    ratios = {t: np.sort((e[stat].values[tb == t] / pred[tb == t])[np.isfinite(e[stat].values[tb == t] / pred[tb == t])]) for t in range(3)}
    return dict(kind='ratio', b=b, cuts=q, ratios=ratios)


def metrics(d, p):
    y = d.y.values; side_over = p > 0.5; hit = np.where(side_over, y == 1, y == 0); conf = np.maximum(p, 1 - p)
    s = conf >= 0.55
    return (f"n={len(d):5d} | model Over {p.mean():5.1%} vs actual {y.mean():5.1%} | Under picks {1 - side_over.mean():4.0%} | "
            f"picks {hit.mean():5.1%} | 55%+ picks {hit[s].mean() if s.any() else float('nan'):5.1%} of {s.sum():4d} | "
            f"Brier {np.mean((np.clip(p, .01, .99) - y) ** 2):.4f}")


def main():
    f = P.features(4)
    lists = {('espnbet', 2024): fetch_list(2024, 58), ('espnbet', 2025): fetch_list(2025, 58), ('dk', 2026): fetch_list(2026, 100)}
    txt = ['Amendment 34 - props refit on recent seasons, players books post props for. Checked on REAL lines.']
    for k, L in lists.items():
        txt.append(f"  list {k}: {len(L)} props, {L.game_id.nunique()} games")
    for st in TYPES.values():
        x = P.stat_rows(f, st)
        cur = P.fit_stat(x, st)
        # A: 2024 rows with an ESPN BET prop for this stat
        LA = lists[('espnbet', 2024)]; LA = LA[LA.stat == st]
        xa = x.merge(LA[['game_id', 'k1']].drop_duplicates(), on=['game_id', 'k1'])
        fa = fit_rows(xa, st)
        # B: 2023-24 rows of players DK posted this prop for in 2026
        dk = lists[('dk', 2026)]; dk = dk[dk.stat == st]
        ids = set(x[(x.season == 2026)].merge(dk[['game_id', 'k1']].drop_duplicates(), on=['game_id', 'k1']).player_id)
        xb = x[x.season.between(2023, 2024) & x.player_id.isin(ids)]
        fb = fit_rows(xb, st)
        txt.append(f"\n{st}: fit rows A (ESPN BET 2024) {len(xa)}, B (DK-2026 players, 2023-24) {len(xb)}")
        for lab, L in (('2025 ESPN BET lines', lists[('espnbet', 2025)]), ('2026 DK lines', lists[('dk', 2026)])):
            L = L[L.stat == st]
            d = x.drop(columns='line').merge(L[['game_id', 'k1', 'line']], on=['game_id', 'k1'])
            if d.empty:
                continue
            d = d.assign(y=(d[st] > d.line).astype(float))
            d = d[d[st] != d.line]
            for nm, F in (('CURRENT', cur), ('A espnbet', fa), ('B dk-list', fb)):
                p, _ = P.predict(d, F, st)
                txt.append(f"  {lab:20s} {nm:10s} {metrics(d, p)}")
    open(os.path.join(HERE, 'results', 'props_recent.txt'), 'w').write('\n'.join(txt) + '\n')
    print('\n'.join(txt))


if __name__ == '__main__':
    main()
