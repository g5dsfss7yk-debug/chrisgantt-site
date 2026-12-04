"""Amendment 46 (Chris, Dec 4): the card's NFL model vs OPENING lines (2024-25 ESPN BET, 2026 DraftKings).
python core/openers.py -> core/results/openers.txt"""
import os, sys, json, urllib.request
from concurrent.futures import ThreadPoolExecutor
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import nfl
from cfb import pval

CORE = 'https://sports.core.api.espn.com/v2/sports/football/leagues/nfl'
CACHE = os.path.join(nfl.CACHE, 'openers.parquet')
PROV = {2024: '58', 2025: '58', 2026: '100'}


def num(v):
    try:
        return float(str(v).lstrip('ou').replace('PK', '0').replace('EVEN', '0'))
    except Exception:
        return np.nan


def one(r):
    try:
        d = json.load(urllib.request.urlopen(f"{CORE}/events/{int(r.espn)}/competitions/{int(r.espn)}/odds", timeout=30))
    except Exception:
        return None
    for it in d.get('items', []):
        if it['provider']['id'] == PROV[r.season]:
            h = it.get('homeTeamOdds', {}); o = it.get('open', {}); c = it.get('close', {})
            return dict(game_id=r.game_id, book=it['provider']['name'],
                        open_home=num(((h.get('open') or {}).get('pointSpread') or {}).get('alternateDisplayValue')),
                        open_total=num((o.get('total') or {}).get('alternateDisplayValue')),
                        close_home=num(((h.get('close') or {}).get('pointSpread') or {}).get('alternateDisplayValue')),
                        close_total=num((c.get('total') or {}).get('alternateDisplayValue')))
    return None


if os.path.exists(CACHE):
    O = pd.read_parquet(CACHE)
else:
    g = pd.read_csv(os.path.join(nfl.CACHE, 'games.csv'))
    g = g[g.season.between(2024, 2026) & (g.game_type == 'REG') & g.result.notna() & g.espn.notna()]
    with ThreadPoolExecutor(16) as tp:
        O = pd.DataFrame([x for x in tp.map(one, g.itertuples()) if x])
    O.to_parquet(CACHE, index=False)

H = json.load(open(os.path.join(HERE, 'results', 'nfl_test.json')))['H']
f = nfl.build(H)
nfl.TOTAL_MODE = 'ols'
f = f.merge(O, on='game_id', how='left')
f['pm_o'] = np.nan; f['pt_o'] = np.nan; f['pm_c'] = np.nan; f['pt_c'] = np.nan
for S in (2024, 2025, 2026):
    tr = f[f.season.between(nfl.FIRST_FIT, S - 1)]
    bm, _ = nfl.fit(tr, 'margin'); bt, _ = nfl.fit(tr, 'total')
    te = f.season == S
    fo = f[te].copy(); fo['spread_home'] = fo.open_home; fo['total_line'] = fo.open_total
    f.loc[te, 'pm_o'] = nfl.design(fo, 'margin').values @ bm.values
    f.loc[te, 'pt_o'] = nfl.design(fo, 'total').values @ bt.values
x = f[f.season.between(2024, 2026) & f.result.notna() & f.open_home.notna() & f.open_total.notna() & f.pm_o.notna() & f.pt_o.notna()].copy()
x = x.sort_values('gameday').reset_index(drop=True)
x['open_margin'] = -x.open_home                              # home margin implied by the opener
x['raw_s'] = x.pm_o - x.open_margin; x['raw_t'] = x.pt_o - x.open_total


def center(col):
    keys = (x.season * 100 + x.week).values; v = x[col].values; out = np.full(len(x), np.nan)
    for k in np.unique(keys):
        idx = np.where(keys == k)[0]; first = idx.min()
        prev = v[:first][-100:]
        if len(prev) >= 50:
            out[idx] = np.median(prev)
    return x[col] - out


x['cen_s'] = center('raw_s'); x['cen_t'] = center('raw_t')
# outcomes vs opener and vs close (nflverse closing line)
x['ro_s'] = x.result - x.open_margin; x['rc_s'] = x.result - x.spread_line
x['ro_t'] = x.total - x.open_total;   x['rc_t'] = x.total - x.total_line
x['mv_s'] = x.spread_line - x.open_margin; x['mv_t'] = x.total_line - x.open_total
P = (('2024-25 (ESPN BET open)', 2024, 2025), ('2026 (DK open)', 2026, 2026))
txt = ['Amendment 46 - card NFL model vs OPENING lines (pushes out). Pass = 52.4%+ both, 100+ each, p < 0.05.',
       f"games: {len(x)} ({', '.join(f'{s}: {int((x.season == s).sum())}' for s in (2024, 2025, 2026))})"]
for kind, ro, rc, mv in (('SPREAD', 'ro_s', 'rc_s', 'mv_s'), ('TOTAL', 'ro_t', 'rc_t', 'mv_t')):
    txt.append(f'\n{kind}')
    for lab, ecol in (('centered (as card)', 'cen_s' if kind == 'SPREAD' else 'cen_t'), ('raw', 'raw_s' if kind == 'SPREAD' else 'raw_t')):
        for thr in (0, 1, 2):
            out, extra = [], []
            for per, a, b in P:
                s = x.season.between(a, b) & x[ecol].notna() & (x[ecol].abs() >= thr)
                e = x[ecol][s]; side = e > 0
                o = x[ro][s]; okk = o != 0
                w = np.where(side, o > 0, o < 0)[okk.values]; out.append((int(w.sum()), int(okk.sum())))
                c = x[rc][s]; okc = c != 0
                wc = np.where(side, c > 0, c < 0)[okc.values]
                m = x[mv][s]; tow = np.where(side, m > 0, m < 0); still = (m != 0).values
                extra.append(f"vs close {wc.mean():.1%} | line moved toward pick {tow[still].mean():.0%} of {int(still.sum())}")
            p = pval(out[0][0] + out[1][0], out[0][1] + out[1][1])
            ok = all(n >= 100 and w / n >= .524 for w, n in out) and p < .05
            txt.append(f"  {lab:18s} edge {thr}+ | " + ' | '.join(f"{P[k][0]} {w / max(n, 1):.1%} of {n} ({extra[k]})" for k, (w, n) in enumerate(out))
                       + f" | p={p:.3f} | {'PASSES' if ok else 'fails'}")
    by = []
    for s_ in (2024, 2025, 2026):
        s = (x.season == s_) & x[('cen_s' if kind == 'SPREAD' else 'cen_t')].notna()
        e = x[('cen_s' if kind == 'SPREAD' else 'cen_t')][s]; o = x[ro][s]; ok_ = o != 0
        by.append(f"{s_} {np.where(e > 0, o > 0, o < 0)[ok_.values].mean():.1%} of {int(ok_.sum())}")
    txt.append('  centered by season vs opener: ' + ' | '.join(by))
open(os.path.join(HERE, 'results', 'openers.txt'), 'w').write('\n'.join(txt) + '\n')
print('\n'.join(txt))

# ---- 46b leak check (rule 7f)
txt.append('\n46b LEAK CHECK (centered edge 0+, vs opener):')
quiet_qb = (x.t_qb_change == 0) & (x.t_backup_qb == 0)
small_s = (x.spread_line - x.open_margin).abs() < 1.5
small_t = (x.total_line - x.open_total).abs() < 1.5
for kind, ecol, ro, small in (('SPREAD', 'cen_s', 'ro_s', small_s), ('TOTAL', 'cen_t', 'ro_t', small_t)):
    for lab, m in (('all games', x[ecol].notna()), ('(a) no QB change/backup', quiet_qb), ('(b) line moved < 1.5', small),
                   ('(c) both', quiet_qb & small), ('line moved 1.5+ (news games)', ~small)):
        parts = []
        for per, a, b in P:
            s = m & x.season.between(a, b) & x[ecol].notna() & (x[ro] != 0)
            w = np.where(x[ecol][s] > 0, x[ro][s] > 0, x[ro][s] < 0)
            parts.append(f"{per} {w.mean():.1%} of {int(s.sum())}")
        txt.append(f"  {kind:6s} {lab:30s} " + ' | '.join(parts))
open(os.path.join(HERE, 'results', 'openers.txt'), 'w').write('\n'.join(txt) + '\n')
print('\n'.join(txt[-10:]))
