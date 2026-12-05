"""Amendment 47 6b on the NFL card (Chris, Dec 5: "Add it to the NFL card as a lean").
Each team's LEAD pass rate over expected (nflverse pass_oe on plays when leading by 8+ in Q3-4), last 16 games (8+ games,
20+ such plays), percentile among all teams - exactly the numbers test 47 used. A favorite by 3+ in the bottom 25% SITS ON
THE LEAD -> underdog spread: a FINDING LEAN, not proven (core/RESULTS.md)."""
import os, sys, re, time, urllib.request
import pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import data

D = os.path.join(data.DATA, 'nfl')
REL = 'https://github.com/nflverse/nflverse-data/releases/download'
COLS = ['game_id', 'play_id', 'season', 'week', 'season_type', 'posteam', 'defteam', 'home_team', 'away_team', 'qtr', 'down',
        'game_seconds_remaining', 'fixed_drive', 'score_differential', 'wp', 'pass', 'rush', 'qb_dropback', 'sack', 'epa',
        'yards_gained', 'air_yards', 'pass_oe', 'xpass', 'no_huddle', 'two_point_attempt', 'play_type']    # = core/style_data.py


def _fresh_2026(hours=6):
    """current season's slim pbp is re-downloaded when older than 6 hours (the Dec 5 stale-cache lesson)."""
    import pyarrow.parquet as pq
    out = os.path.join(D, 'style_pbp_2026.parquet')
    if os.path.exists(out) and time.time() - os.path.getmtime(out) < hours * 3600:
        return
    raw = out + '.raw'
    urllib.request.urlretrieve(f'{REL}/pbp/play_by_play_2026.parquet', raw)
    have = set(pq.read_schema(raw).names)
    pd.read_parquet(raw, columns=[c for c in COLS if c in have]).to_parquet(out, index=False)
    os.remove(raw)


def lead_pct():
    """-> (DataFrame team, lead_proe, pct, games; last 2026 week in the data)."""
    _fresh_2026()
    p = pd.concat([pd.read_parquet(os.path.join(D, f'style_pbp_{y}.parquet')) for y in (2024, 2025, 2026)], ignore_index=True)
    p = p[((p['pass'] == 1) | (p.rush == 1)) & (p.two_point_attempt != 1) & p.posteam.notna() & p.epa.notna()]
    p = p.assign(lp=p.pass_oe.where((p.score_differential >= 8) & p.qtr.isin([3, 4])))
    tg = (p.groupby(['game_id', 'posteam']).agg(season=('season', 'first'), week=('week', 'first'), s=('lp', 'sum'), c=('lp', 'count'))
          .reset_index().sort_values(['season', 'week']))
    last16 = tg.groupby('posteam').tail(16)
    t = last16.groupby('posteam').agg(s=('s', 'sum'), c=('c', 'sum'), games=('game_id', 'count')).reset_index()
    t = t[(t.games >= 8) & (t.c >= 20)].assign(lead_proe=lambda x: x.s / x.c)
    t['pct'] = t.lead_proe.rank(pct=True)
    return t.rename(columns={'posteam': 'team'})[['team', 'lead_proe', 'pct', 'games']], int(p[p.season == 2026].week.max())


def record():
    """the tested 6b line, read from core/results/style_tests.txt (rule 1: numbers come from the test file)."""
    for ln in open(os.path.join(HERE, 'results', 'style_tests.txt')):
        if 'favorite sits on the lead -> underdog spread' in ln and 'PASSES' in ln or 'fails' in ln and 'sits on the lead -> underdog' in ln:
            m = re.findall(r'(\d{4}-\d\d) ([\d.]+%) of (\d+)', ln)
            return ' / '.join(f'{pc} of {n} {yr}' for yr, pc, n in m)
    return 'record not found in core/results/style_tests.txt'


def flag(hn, an, sp, LP):
    """sp = DK spread, home number (negative = home favored). -> (dog team, dog line, favorite, fav pct) if 6b flags, else
    (None, None, favorite or None, pct or None)."""
    fav, dog, dl = (hn, an, sp) if sp <= -3 else (an, hn, -sp) if sp >= 3 else (None, None, None)
    if fav is None:
        return None, None, None, None
    r = LP[LP.team == fav]
    if r.empty:
        return None, None, fav, None
    pct = float(r.pct.iloc[0])
    return (dog, abs(dl), fav, pct) if pct <= .25 else (None, None, fav, pct)
