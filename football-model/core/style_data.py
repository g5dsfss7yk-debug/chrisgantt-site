"""Style data for amendment 47: slim copies of full nflverse play-by-play (2010-26) and participation (2016-25).
python core/style_data.py  -> data/core/nfl/style_pbp_{y}.parquet, style_part_{y}.parquet"""
import os, sys, urllib.request
import pandas as pd, pyarrow.parquet as pq
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import data
OUT = os.path.join(data.DATA, 'nfl'); REL = 'https://github.com/nflverse/nflverse-data/releases/download'
PBP = ['game_id', 'play_id', 'season', 'week', 'season_type', 'posteam', 'defteam', 'home_team', 'away_team', 'qtr', 'down',
       'game_seconds_remaining', 'fixed_drive', 'score_differential', 'wp', 'pass', 'rush', 'qb_dropback', 'sack', 'epa',
       'yards_gained', 'air_yards', 'pass_oe', 'xpass', 'no_huddle', 'two_point_attempt', 'play_type']
PART = ['nflverse_game_id', 'play_id', 'number_of_pass_rushers', 'was_pressure', 'defense_man_zone_type']


def get(kind, name, cols, y):
    out = os.path.join(OUT, f'style_{kind}_{y}.parquet')
    if os.path.exists(out) and y != 2026:
        return
    raw = out + '.raw'
    urllib.request.urlretrieve(f'{REL}/{name}', raw)
    have = set(pq.read_schema(raw).names)
    pd.read_parquet(raw, columns=[c for c in cols if c in have]).to_parquet(out, index=False)
    os.remove(raw)
    print('ok', kind, y, flush=True)


for y in range(2010, 2027):
    get('pbp', f'pbp/play_by_play_{y}.parquet', PBP, y)
for y in range(2016, 2026):
    get('part', f'pbp_participation/pbp_participation_{y}.parquet', PART, y)
