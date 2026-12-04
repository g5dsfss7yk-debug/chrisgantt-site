"""core NFL PARLAY card (Chris, Nov 29: parlays built by the tool, not by hand - CLAUDE.md rule 0).
python core/parlay_card.py --week 12 [--games LV@CLE,CAR@TB] [--n 3] [--no-read GAME,...]

READ GATE (Chris, Dec 4: "Yes, add the read gate"; rule 6h/7d): no parlays until Chris's read is logged for EVERY game
(python core/log_entry.py read ...), or the game is passed in --no-read (Chris gave no read). A leg the read contradicts is
NOT VERIFIED and never a leg: total read Over/Under blocks the opposite total; a spread/winner read on one team blocks the
other team's spread leg and teaser leg.

Runs core/card_nfl.py and core/props_card.py, then builds parlays ONLY from legs the cards left clean:
  game legs  - the >> PLAY spread and total of a game whose card block has NO "NOT VERIFIED" line (rule 0/6);
               the proven teaser leg is listed separately (a teaser is its own bet type)
  prop legs  - props_card lines with no NOT VERIFIED flag, not Out; O/U props need model chance above the -110 break-even;
               anytime TD props (Chris, Nov 29) ranked by model chance, listed with the fair price
Fixed selection rule (no judgment): legs ranked within type (totals and spreads by edge, props by model chance);
parlay k takes, in order, the best unused total, spread, prop, anytime TD (first 3 that fit); every leg is used once;
never two legs from the same team (rule 6k; a game total belongs to no team), at most 3 legs per game across ALL parlays.
Every leg is a LEAN. DK shows the parlay price on the slip; this tool gives no parlay hit chance."""
import os, sys, re, argparse, subprocess
from datetime import datetime, timezone
import pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
BE110 = 110 / 210


def game_legs(text, games):
    legs, teasers, blocked = [], [], {}
    for blk in re.split(r'\n(?=[A-Z]{2,3} @ [A-Z]{2,3}  )', text):
        m = re.match(r'([A-Z]{2,3}) @ ([A-Z]{2,3})  (.*)', blk)
        if not m or 'not carded' in blk:
            continue
        an, hn = m.group(1), m.group(2); gk = f'{an}@{hn}'
        if games and gk not in games:
            continue
        live = 'IN PROGRESS' in blk
        nv = [l.strip(' *') for l in blk.splitlines() if 'NOT VERIFIED' in l and 'BAD WEATHER' not in l]
        tl = re.search(r'>> TEASER LEG\s+(\S+) (\+[\d.]+) -> (\+[\d.]+)', blk)
        if tl:
            teasers.append(dict(game=gk, text=f"{tl.group(1)} {tl.group(2)} -> {tl.group(3)} (6-pt teaser leg, the only PROVEN bet type)",
                                blocked=nv))
        if nv:
            blocked[gk] = nv; continue
        p = re.search(r'>> PLAY: .*?SPREAD (\S+) ([+-][\d.]+) \(([-+\d.]+)\) edge ([\d.]+) \| TOTAL (Over|Under) ([\d.]+) \(([-+\d.]+)\) edge ([\d.]+)', blk)
        if not p:
            continue
        legs.append(dict(game=gk, team=p.group(1), kind='spread', side='', score=float(p.group(4)), live=live,
                         text=f"{p.group(1)} {p.group(2)} ({p.group(3)}), edge {p.group(4)}"))
        if 'COIN FLIP' not in blk.split('>> PLAY:')[1].splitlines()[0]:   # Chris, Nov 30 (B): totals with edge < 0.5 are not parlay legs
          legs.append(dict(game=gk, team=None, kind='total', side=p.group(5), score=float(p.group(8)), live=live,
                         text=f"{gk} {p.group(5)} {p.group(6)} ({p.group(7)}), edge {p.group(8)}"))
    return legs, teasers, blocked


def prop_legs(games, today):
    L = pd.read_csv(os.path.join(HERE, 'picks', 'props_log.csv'))
    L = L[L.logged_at.astype(str).str.startswith(today) & L.game.isin(games)]
    if 'exclude' in L:
        L = L[L.exclude.fillna('').eq('')]
    L = L[(L.nv.astype(str) == 'False') & (L.out.astype(str) == 'False') & ((L.stat.eq('anytime_td')) | (L.chance > BE110))]
    L = L.sort_values('logged_at').drop_duplicates(['game', 'player', 'stat'], keep='last')
    short = {'passing_yards': 'pass yds', 'rushing_yards': 'rush yds', 'receiving_yards': 'rec yds', 'receptions': 'receptions'}
    return [dict(game=r.game, team=r.team, kind='td' if r.stat == 'anytime_td' else 'prop', side=r.side, score=float(r.chance), live=False,
                 text=(f"{r.player} ({r.team}) anytime TD: model {r.chance:.0%}, fair price {r.fair}" if r.stat == 'anytime_td' else
                       f"{r.player} ({r.team}) {r.side} {r.line:g} {short[r.stat]}: model {r.chance:.0%}, fair price {r.fair}")
                      + (f"  [{r.flags}]" if isinstance(r.flags, str) and r.flags else ''))
            for r in L.assign(fair=L.fair.astype(str).map(lambda v: v if v.startswith(('-', '+')) else '+' + v)).itertuples()]


def reads_for(games, text):
    """Chris's reads (log.csv, market chris_read) for these games at this card's kickoff."""
    L = pd.read_csv(os.path.join(HERE, 'picks', 'log.csv'), dtype={'event': str})
    card = L[L.game.isin(games) & L.market.eq('spread')].sort_values('logged_at').drop_duplicates('game', keep='last')
    ko = dict(zip(card.game, card.kickoff))
    R = L[L.market.eq('chris_read') & L.game.isin(games)]
    return {gk: R[(R.game == gk) & (R.kickoff == ko.get(gk))] for gk in games}


def contradicts(leg, gk, rd):
    """True if Chris's read rd (a log row) contradicts this leg (rule 6h)."""
    home = gk.split('@')[1]
    if rd.side in ('over', 'under'):
        return leg['kind'] == 'total' and leg['side'].lower() != rd.side
    read_team = home if rd.side == 'home' else gk.split('@')[0]
    return leg['kind'] in ('spread', 'teaser') and leg['team'] != read_team


def build(legs, n, skip_cap=False):
    pools = {k: sorted([l for l in legs if l['kind'] == k], key=lambda l: -l['score']) for k in ('total', 'spread', 'prop', 'td')}
    used, out, games_used = set(), [], {}
    for _ in range(n):
        par = []
        for k in ('total', 'spread', 'prop', 'td', 'prop', 'td'):
            if len(par) == 3:
                break
            for l in pools[k]:
                if id(l) in used:
                    continue
                if not skip_cap and l['team'] and any(x['team'] == l['team'] for x in par):
                    continue
                if not skip_cap and sum(x['game'] == l['game'] for x in par) + games_used.get(l['game'], 0) >= 3:   # rule 6k: 3 bets per game, ALL parlays
                    continue
                par.append(l); used.add(id(l)); break
        if len(par) < 2:
            break
        out.append(par)
        for x in par:
            games_used[x['game']] = games_used.get(x['game'], 0) + 1
    return out


def main(week, games, n, skip_cap=False, no_read=frozenset()):
    now = datetime.now(timezone.utc); today = now.strftime('%Y-%m-%d')
    card = os.path.join(HERE, 'cards', f"nfl_{datetime.now().strftime('%Y-%m-%d')}_gameday.txt")
    run = subprocess.run([sys.executable, os.path.join(HERE, 'card_nfl.py'), '--week', str(week)], capture_output=True, text=True)
    text = run.stdout
    if run.returncode != 0 or not re.search(r'\n[A-Z]{2,3} @ [A-Z]{2,3}  ', text):   # no card = no checks = no picks
        sys.exit(f"STOP: core/card_nfl.py failed (rc {run.returncode}) - no game checks, so NO parlays.\n{run.stderr[-1500:]}")
    open(card, 'w').write(text)
    if not games:
        games = {f'{a}@{h}' for a, h in re.findall(r'\n([A-Z]{2,3}) @ ([A-Z]{2,3})  ', '\n' + text)
                 if not re.search(rf'\n{a} @ {h}  [^\n]*\n  \[STATUS_FINAL', '\n' + text)}
    pr = subprocess.run([sys.executable, os.path.join(HERE, 'props_card.py'), '--week', str(week), '--card', card, '--games', ','.join(sorted(games))],
                        capture_output=True, text=True)
    if pr.returncode != 0:
        sys.exit(f"STOP: core/props_card.py failed (rc {pr.returncode}) - NO parlays.\n{pr.stderr[-1500:]}")
    gl, teasers, blocked = game_legs(text, games)
    RD = reads_for(games, text)
    missing = sorted(gk for gk in games if RD[gk].empty and gk not in no_read)
    if missing:
        sys.exit("STOP - READ GATE (rule 6h/7d): no read from Chris logged for " + ', '.join(missing) + ". Ask Chris for his read, log it:\n"
                 "  python core/log_entry.py read --game A@H --market total|spread|winner --side over|under|home|away --line X --note \"...\"\n"
                 "or, if Chris has no read for a game, re-run with --no-read " + ','.join(missing) + ". NO parlays until then.")
    read_lines, keep = [], []
    for l in gl:
        hit = [r for _, r in RD[l['game']].iterrows() if contradicts(l, l['game'], r)]
        if hit:
            read_lines.append(f"  {l['game']}: {l['kind']} {l['text']} - contradicts Chris's read ({hit[0].pick} {'' if pd.isna(hit[0].line) else hit[0].line}) - NOT VERIFIED, not a leg")
        else:
            keep.append(l)
    gl = keep
    for t in teasers:
        tm = t['text'].split()[0]
        hit = [r for _, r in RD[t['game']].iterrows() if contradicts(dict(kind='teaser', team=tm, side=''), t['game'], r)]
        if hit:
            t['blocked'] = [f"contradicts Chris's read ({hit[0].pick})"] + t['blocked']
    legs = gl + prop_legs(games, today)
    print(f"core NFL PARLAY card - {now:%Y-%m-%d %H:%M} UTC - games: {', '.join(sorted(games))}")
    print("Legs come ONLY from clean card lines (rule 0). Every leg is a LEAN; DK shows the parlay price on the slip.\n")
    for gk in sorted(games):
        if gk in no_read:
            print(f"  READ: {gk} - Chris gave no read (--no-read)")
        for _, r in RD[gk].iterrows():
            print(f"  READ: {gk} - {r.label} ({r.pick}{'' if pd.isna(r.line) else ' ' + format(r.line, 'g')})")
    for x in read_lines:
        print(x)
    for gk, why in blocked.items():
        print(f"  {gk}: spread/total NOT used - {why[0]}" + (f" (+{len(why) - 1} more)" if len(why) > 1 else ''))
    for t in teasers:
        print(f"  TEASER LEG {t['game']}: {t['text']}" + (f" - NOT VERIFIED: {t['blocked'][0]}" if t['blocked'] else ''))
    tds = sorted([l for l in legs if l['kind'] == 'td'], key=lambda l: -l['score'])
    if tds:
        print("\nANYTIME TD (clean lines, best model chance first - bet only if DK pays MORE than the fair price):")
        for l in tds[:6]:
            print(f"  - {l['text']}")
    P = build(legs, n, skip_cap)
    if skip_cap:
        print('\n** RULE 6k SKIPPED by Chris (3-bet cap and one-leg-per-team) - these parlays are HIS CALL, not counted in the model record')
    if not P:
        print("\n  No parlay: fewer than 2 clean legs across these games.")
    for i, par in enumerate(P, 1):
        print(f"\nPARLAY {i}")
        for l in par:
            print(f"  - {l['text']}" + ('  [IN PROGRESS: pregame line, edge holds only at that line]' if l['live'] else ''))
    ou = [l['side'] for par in P for l in par if l['side'] in ('Over', 'Under')]
    if ou:
        sh = ou.count('Over') / len(ou)
        print(f"\nBIAS CHECK (rule 7b): {ou.count('Over')} Overs / {ou.count('Under')} Unders in these parlays" + ('  << past 65% one way' if max(sh, 1 - sh) > 0.65 else ''))
    print("Prop legs: bet only if DK's price on the slip is better than the fair price (ESPN shows no DK prop prices).")


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--week', type=int, required=True); ap.add_argument('--games'); ap.add_argument('--n', type=int, default=3); ap.add_argument('--skip-cap', action='store_true')
    ap.add_argument('--no-read', default='')
    a = ap.parse_args()
    main(a.week, set(a.games.split(',')) if a.games else None, a.n, a.skip_cap, frozenset(x for x in a.no_read.split(',') if x))
