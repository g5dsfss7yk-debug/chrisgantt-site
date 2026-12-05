"""core live scoreboard: grades core/picks/log.csv from ESPN finals and prints the live record.
python core/scoreboard.py            (all leagues)   |   python core/scoreboard.py --date 2026-11-28   (one day)
Records by market, by side (Over/Under, home/away), by label, the defense-first live test and Chris's reads.
Chris's placed bets (core/picks/bets.csv) are summarized from their recorded results."""
import os, sys, json, argparse, urllib.request
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
LOG = os.path.join(HERE, 'picks', 'log.csv'); BETS = os.path.join(HERE, 'picks', 'bets.csv')
ESPN = {'cfb': 'https://site.api.espn.com/apis/site/v2/sports/football/college-football',
        'nfl': 'https://site.api.espn.com/apis/site/v2/sports/football/nfl'}
NAMES = {'spread': 'Spread (main card)', 'winner': 'Winner (main card)', 'total': 'Total (main card)',
         'df_spread': 'Spread (defense-first live test)', 'gs_spread': 'Spread (game-script finding lean)', 'df_total': 'Total (defense-first live test)',
         'teaser_leg': 'NFL teaser leg (TESTED PICK)', 'chris_read': "Chris's game-day reads",
         'live_spread': "Chris's LIVE bets - spread", 'live_total': "Chris's LIVE bets - total", 'live_winner': "Chris's LIVE bets - winner"}


def final(league, eid, cache):
    k = (league, eid)
    if k not in cache:
        try:
            s = json.load(urllib.request.urlopen(f'{ESPN[league]}/summary?event={eid}', timeout=30))
            c = s['header']['competitions'][0]
            if c['status']['type'].get('completed'):
                sc = {x['homeAway']: float(x['score']) for x in c['competitors']}
                cache[k] = (sc['home'], sc['away'])
            else:
                cache[k] = None
        except Exception:
            cache[k] = None
    return cache[k]


def grade_row(r, hs, as_):
    has_line = str(r.line) not in ('', 'nan', 'None')
    if r.market in ('chris_read', 'live_spread', 'live_total', 'live_winner'):          # Dec 4: reads/live bets on any market
        if r.side in ('over', 'under'):
            res = (hs + as_ - float(r.line)) * (1 if r.side == 'over' else -1)
        elif has_line and r.market != 'live_winner':
            res = ((hs - as_) if r.side == 'home' else (as_ - hs)) + float(r.line)
        else:
            res = (hs - as_) * (1 if r.side == 'home' else -1)
    elif r.market in ('spread', 'df_spread', 'gs_spread', 'teaser_leg'):
        res = ((hs - as_) if r.side == 'home' else (as_ - hs)) + float(r.line)
    elif r.market in ('total', 'df_total'):
        res = (hs + as_ - float(r.line)) * (1 if r.side == 'over' else -1)
    else:                                                   # winner, chris_read (pick to win)
        res = (hs - as_) * (1 if r.side == 'home' else -1)
    return 'win' if res > 0 else 'loss' if res < 0 else 'push'


def rec(x):
    w, l, p = (x == 'win').sum(), (x == 'loss').sum(), (x == 'push').sum()
    return f"{w}-{l}" + (f"-{p}" if p else '') + (f" ({w / (w + l):.0%})" if w + l else '')


def main(day=None):
    L = pd.read_csv(LOG, dtype={'event': str, 'result': object, 'label': object})
    cache = {}
    todo = L[L.result.isna() | (L.result == '')]
    for i, r in todo.iterrows():
        f = final(r.league, r.event, cache)
        if f:
            L.loc[i, 'result'] = grade_row(r, *f)
    L.to_csv(LOG, index=False)
    g = L[L.result.isin(['win', 'loss', 'push'])].copy()
    if day:
        g = g[g.kickoff.astype(str).str.startswith(day)]
    pend = L[~L.result.isin(['win', 'loss', 'push'])]
    if day:
        pend = pend[pend.kickoff.astype(str).str.startswith(day)]
    print(f"core LIVE SCOREBOARD{' - ' + day if day else ''} (ESPN finals) - {len(g)} graded, {len(pend)} pending\n")
    for lg in ('cfb', 'nfl'):
        x = g[g.league == lg]
        if x.empty:
            continue
        print(f"{'COLLEGE' if lg == 'cfb' else 'NFL'}")
        for mk in ('spread', 'winner', 'total', 'teaser_leg', 'df_spread', 'gs_spread', 'df_total', 'chris_read', 'live_spread', 'live_total', 'live_winner'):
            y = x[x.market == mk]
            if y.empty:
                continue
            extra = ''
            if mk in ('total', 'df_total'):
                extra = f"   Overs {rec(y[y.side == 'over'].result)} | Unders {rec(y[y.side == 'under'].result)}"
            elif mk in ('spread', 'df_spread', 'gs_spread'):
                extra = f"   home {rec(y[y.side == 'home'].result)} | away {rec(y[y.side == 'away'].result)}"
            if mk.startswith('live_') or mk == 'chris_read':                  # profit per $1 at the logged price
                pr = pd.to_numeric(y.price, errors='coerce')
                pay = pr.map(lambda v: 100 / -v if v < 0 else v / 100 if v == v else 100 / 110)
                u = (y.result == 'win') * pay - (y.result == 'loss') * 1.0
                extra += f"   profit per $1 {u.mean():+.2f} ({len(y)} graded)"
            print(f"  {NAMES[mk]:34s} {rec(y.result):14s}{extra}")
        print()
    if os.path.exists(BETS):
        B = pd.read_csv(BETS, dtype=str)
        if day:
            B = B[B.logged_at.str.startswith(day) | B.logged_at.str.startswith((pd.Timestamp(day) + pd.Timedelta(days=1)).strftime('%Y-%m-%d'))]
        if len(B):
            won = B.result.fillna('').str.startswith('win'); lost = B.result.fillna('').str.startswith('loss')
            print(f"CHRIS'S PLACED BETS: {won.sum()}-{lost.sum()} settled, {(~won & ~lost).sum()} open (results as recorded in core/picks/bets.csv)")
            for _, b in B.iterrows():
                print(f"  {b.game:34s} {b.bet_type:8s} {str(b.legs)[:44]:44s} ${b.stake:>3s} {str(b.result)[:40] if isinstance(b.result, str) and b.result else 'OPEN'}")


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--date')
    main(ap.parse_args().date)
