"""core NFL PROPS card (Chris, Nov 29). Every prop is a LEAN: DK's prices beat this model on 125 logged prices (core/RESULTS.md).
python core/props_card.py --week 12 [--card core/cards/nfl_2026-11-29_gameday.txt] [--games NO@CIN,ATL@MIN]

Lines: DK main player lines from ESPN (sports.core.api.espn.com propBets, provider 100). ESPN does NOT give DK's prop PRICES, so
each prop shows the model's chance and the FAIR price - bet it only if DK's price on the slip is better than the fair price.
Model: core/props_nfl.py as tested (HP=4, fitted on 2014-19 only), run at DK's line. Stats: passing/rushing/receiving yards,
receptions, anytime TD (no rush attempts - Chris's rule).
Checks (CLAUDE.md rule 6): (a) ESPN Out/Doubtful/IR -> no prop, Questionable -> NOT VERIFIED; (b)(i) team QB Out / backup /
changed -> that team's passing+receiving NOT VERIFIED; (c) top-2 target or lead RB teammate Out -> NOT VERIFIED (inherits);
(d) line moved 2+ since DK's open -> CHANGE; (e) bad weather -> passing/receiving/receptions Overs NOT VERIFIED; (g) ROLE CHECK (card.role_check rule):
projection >1.5x / <0.67x both the season and last-3 average, or no target/carry in >25% of games -> NOT VERIFIED;
(j) model 15+ pts above the -110 break-even -> NOT VERIFIED; (k) at most 3 per game, never two from the same team.
The game-level flags (QB, weather, dome) come from core/card_nfl.py's output (re-run or the --card file)."""
import os, sys, re, json, argparse, subprocess, urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
import numpy as np, pandas as pd, warnings
warnings.filterwarnings('ignore', category=RuntimeWarning)
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import props_nfl as P, nfl

SITE = 'https://site.api.espn.com/apis/site/v2/sports/football/nfl'
CORE = 'https://sports.core.api.espn.com/v2/sports/football/leagues/nfl'
ESPN2NFLV = {'LAR': 'LA', 'WSH': 'WAS', 'JAC': 'JAX'}
# Chris, Dec 1: "Keep receptions props only, drop yards props" (amendment 39: on DK 2026 lines the model's yards chances carry
# almost no information; receptions 60%+ picks hit 61%). Passing/rushing/receiving yards and anytime TD are no longer carded.
TYPES = {'Total Receptions (incl. overtime)': 'receptions'}
SHORT = {'passing_yards': 'pass yds', 'rushing_yards': 'rush yds', 'receiving_yards': 'rec yds', 'receptions': 'receptions', 'anytime_td': 'anytime TD'}
BE110 = 110 / 210
HP = 4
LOG = os.path.join(HERE, 'picks', 'props_log.csv')


def get(url):
    return json.load(urllib.request.urlopen(url.replace('http://', 'https://'), timeout=30))


def fair(p):
    p = min(max(p, 0.01), 0.99)
    return f"{-round(100 * p / (1 - p)):d}" if p >= 0.5 else f"+{round(100 * (1 - p) / p):d}"


def ew_now(v, se, season):
    m = se >= season - 1
    if not m.any():
        return np.nan, 0
    v, n = v[m].astype(float), m.sum(); ages = n - np.arange(n); w = 0.5 ** (ages / HP)
    return float(np.sum(w * v) / w.sum()), int(n)


def card_flags(text):
    """Per game (AN@HN): bad weather, dome, wind_x/cold_x, and the teams whose QB is NOT VERIFIED (out / backup / change)."""
    out = {}
    for blk in re.split(r'\n(?=[A-Z]{2,3} @ [A-Z]{2,3}  )', text):
        m = re.match(r'([A-Z]{2,3}) @ ([A-Z]{2,3})  ', blk)
        if not m:
            continue
        g = dict(bad='BAD WEATHER' in blk, dome='dome/closed roof' in blk, wind_x=0.0, cold_x=0.0, wx_missing=0.0, qb={}, so={})
        for t, ps, nm in re.findall(r'\*\* ([A-Z]{2,3}) starter (\w+) (.+?): (?:Out|Doubtful|Injured Reserve)', blk):
            g['so'].setdefault(t, []).append((re.sub(r'\d', '', ps), nm))
        w = re.search(r'forecast\): (-?\d+)F, gusts (\d+)', blk)
        if w:
            g['wind_x'] = max(float(w.group(2)) - 10, 0); g['cold_x'] = max(40 - float(w.group(1)), 0)
        elif not g['dome']:
            g['wx_missing'] = 1.0
        for t, why in re.findall(r'NOT VERIFIED: ([A-Z]{2,3}) QB .*? is (\w+)', blk):
            g['qb'].setdefault(t, []).append(f'QB {why}')
        for t in re.findall(r'BACKUP QB: .*?\(([A-Z]{2,3})\)', blk):
            g['qb'].setdefault(t, []).append('backup QB')
        for t in re.findall(r'QB CHANGE: ([A-Z]{2,3}) starter', blk):
            g['qb'].setdefault(t, []).append('QB change')
        out[f'{m.group(1)}@{m.group(2)}'] = g
    return out


def main(week, card=None, games=None):
    now = datetime.now(timezone.utc)
    if card:
        text = open(card).read()
    else:
        text = subprocess.run([sys.executable, os.path.join(HERE, 'card_nfl.py'), '--week', str(week)], capture_output=True, text=True).stdout
    GF = card_flags(text)
    if not GF:   # no card blocks = no QB/weather/injury checks -> stop (rule 6)
        sys.exit('STOP: no core/card_nfl.py game blocks found - props need the card checks. Re-run the NFL card.')
    sb = get(f'{SITE}/scoreboard?week={week}&seasontype=2')
    ev = []
    for e in sb['events']:
        c = e['competitions'][0]
        if c['status']['type']['state'] == 'post':
            continue
        tm = {x['homeAway']: x['team']['abbreviation'] for x in c['competitors']}
        hn, an = ESPN2NFLV.get(tm['home'], tm['home']), ESPN2NFLV.get(tm['away'], tm['away'])
        if games and f'{an}@{hn}' not in games:
            continue
        ev.append((e, c, hn, an))
    pg = P.player_games()
    pg = pg[pg.season >= 2025]
    print(f"core NFL PROPS card - {now:%Y-%m-%d %H:%M} UTC. Lines = DK main lines via ESPN. Every prop is a LEAN "
          "(DK's prices beat this model on 125 logged prices: Brier 0.2284 vs DK 0.2154).")
    print("ESPN does not show DK's prop PRICES: bet a prop only if DK's price on your slip is BETTER than the fair price shown.\n")
    feats = P.features(HP)
    Fs = {st: P.fit_stat(P.stat_rows(feats, st), st) for st in TYPES.values()}
    lg25 = {}
    sch = nfl.schedule()
    tt_ = pd.concat([sch.total_line / 2 + sch.spread_line / 2, sch.total_line / 2 - sch.spread_line / 2])
    lgtt = float(tt_[pd.concat([sch.season, sch.season]) == 2025].mean())
    # opponent allowed per position group (team-game sums), for the opponent factor
    grp = pg.assign(pgp=np.where(pg.position == 'FB', 'RB', pg.position))
    allowed = grp.groupby(['game_id', 'opponent_team', 'pgp', 'season', 'kick'])[list(TYPES.values())].sum().reset_index().sort_values('kick')
    rows_all, picks_all = [], []
    for e, c, hn, an in ev:
        gk = f'{an}@{hn}'; gf = GF.get(gk, dict(bad=False, dome=False, wind_x=0, cold_x=0, wx_missing=1.0, qb={}))
        sm = get(f'{SITE}/summary?event={e["id"]}')
        inj = {}
        for t in sm.get('injuries', []):
            for i in t.get('injuries', []):
                inj[' '.join(P.toks(i['athlete']['displayName']))] = i.get('status')
        sp, tot = None, None
        for o in sm.get('pickcenter', []):
            if 'spread' in o and o.get('overUnder'):
                sp, tot = float(o['spread']), float(o['overUnder']); break
        try:
            items = []
            for pgx in (1, 2, 3):
                d = get(f'{CORE}/events/{e["id"]}/competitions/{e["id"]}/odds/100/propBets?limit=1000&page={pgx}')
                items += d['items']
                if pgx >= d.get('pageCount', 1):
                    break
        except Exception as ex:
            print(f"{gk}: no DK props from ESPN ({ex})\n"); continue
        props = {}
        for it in items:
            st = TYPES.get(it['type']['name'])
            if not st or 'athlete' not in it:
                continue
            aid = it['athlete']['$ref'].split('/athletes/')[1].split('?')[0]
            line = it.get('current', {}).get('target', {}).get('value', 0.5) if st != 'anytime_td' else 0.5
            opn = it.get('open', {}).get('target', {}).get('value', line) if st != 'anytime_td' else 0.5
            props[(aid, st)] = (float(line), float(opn), it['athlete']['$ref'])
        with ThreadPoolExecutor(16) as tp:
            ids = sorted({k[0] for k in props}); refs = {k[0]: v[2] for k, v in props.items()}
            names = dict(zip(ids, tp.map(lambda a: get(refs[a]).get('displayName', ''), ids)))
        print(f"{gk}  {pd.to_datetime(c['date']).tz_convert('America/Chicago'):%a %I:%M %p} CT" +
              (("   [game flags: " + '; '.join((['BAD WEATHER - pass/rec/receptions Overs NOT VERIFIED'] if gf['bad'] else []) +
                                        [f'{t} ' + ', '.join(v) for t, v in gf['qb'].items()]) + ']') if gf['bad'] or gf['qb'] else ''))
        team_ttot = {hn: tot / 2 - sp / 2, an: tot / 2 + sp / 2} if sp is not None else {}
        cands = []
        for (aid, st), (line, opn, _) in props.items():
            nm = names.get(aid, ''); k = ' '.join(P.toks(nm))
            h = pg[(pg.k1 == k) & pg.team.isin([hn, an])]
            if h.empty:
                continue
            team = h.team.iloc[-1]; opp = an if team == hn else hn
            h = pg[pg.player_id == h.player_id.iloc[-1]]
            pos = h.position.iloc[-1]
            if st == 'passing_yards' and pos != 'QB':
                continue
            b, n = ew_now(h[st].values, h.season.values, 2026)
            if n < 3 or np.isnan(b):
                continue
            pgp = 'RB' if pos == 'FB' else pos
            a = allowed[(allowed.opponent_team == opp) & (allowed.pgp == pgp)]
            av, _ = ew_now(a[st].values, a.season.values, 2026)
            lgv = allowed[(allowed.season == 2026) & (allowed.pgp == pgp)][st].mean()
            oppf = float(np.clip(av / lgv - 1, -0.8, 2)) if lgv and not np.isnan(av) else 0.0
            # top-2 targets / lead RB on the team (EW, this and last season) - Out on ESPN?
            tm_ = pg[(pg.team == team) & (pg.season == 2026)]
            ewt = tm_.groupby('k1').apply(lambda z: ew_now(z.targets.values, z.season.values, 2026)[0], include_groups=False).dropna()
            ewc = tm_[tm_.position.isin(['RB', 'FB'])].groupby('k1').apply(lambda z: ew_now(z.carries.values, z.season.values, 2026)[0], include_groups=False).dropna()
            top2 = list(ewt.sort_values(ascending=False).index[:2]); lead = ewc.idxmax() if len(ewc) else None
            OUT = ('Out', 'Doubtful', 'Injured Reserve')
            ko = [r for r in top2 if r != k and inj.get(r) in OUT]; ro = lead is not None and lead != k and inj.get(lead) in OUT
            backup = 1.0 if any('backup' in v for v in gf['qb'].get(team, [])) else 0.0
            x = pd.DataFrame([dict(base=b, opp=oppf, tt=(team_ttot.get(team, lgtt) / lgtt - 1), key_out=float(len(ko)), rb_out=float(ro),
                                   quest=float(inj.get(k) == 'Questionable'), backup=backup, wind_x=gf['wind_x'], cold_x=gf['cold_x'],
                                   wx_missing=gf['wx_missing'], dome=float(gf['dome']), line=line)])
            p, pred = P.predict(x, Fs[st], st); p = float(p[0]); proj = float(pred[0]) if pred is not None else None
            flags, nv = [], False
            stt = inj.get(k)
            if stt in OUT:
                flags.append(f'{stt} on ESPN - NO PROP'); nv = True
            elif stt == 'Questionable':
                flags.append('Questionable - NOT VERIFIED'); nv = True
            qbo = [v for v in gf['qb'].get(team, []) if v in ('QB Out', 'QB Doubtful', 'QB Injured')]
            if qbo:   # rule 6(b), handled after the side is known (Chris, Nov 29, option 3)
                pass
            elif st in ('passing_yards', 'receiving_yards', 'receptions') and [v for v in gf['qb'].get(team, []) if v != 'backup QB']:
                # Chris, Nov 29: a BACKUP QB no longer blocks passing/receiving/receptions/TD props (history: model as accurate
                # with a backup, core/RESULTS.md); a QB CHANGE still does
                flags.append(f"{team} {', '.join(v for v in gf['qb'][team] if v != 'backup QB')} - NOT VERIFIED"); nv = True
            if 'backup QB' in gf['qb'].get(team, []) and not qbo:
                flags.append(f"{team} backup QB - props allowed (Chris, Nov 29)")
            inh = (ko if st in ('receiving_yards', 'receptions', 'anytime_td') and pos in ('WR', 'TE', 'RB', 'FB') else []) + \
                  ([lead] if ro and st in ('rushing_yards', 'receiving_yards', 'receptions', 'anytime_td') and pos in ('RB', 'FB') else [])
            # rule 6(c) as written: ANY depth-chart starter teammate Out (card_nfl list) -> players who inherit are NOT VERIFIED
            for ps_, nm_ in gf.get('so', {}).get(team, []):
                if ' '.join(P.toks(nm_)) == k or nm_ in inh:
                    continue
                if ps_ in ('WR', 'TE') and st in ('receiving_yards', 'receptions', 'anytime_td') and pos in ('WR', 'TE', 'RB', 'FB'):
                    inh.append(nm_)
                elif ps_ in ('RB', 'FB') and pos in ('RB', 'FB'):
                    inh.append(nm_)
            if inh:
                flags.append('teammate out (' + ', '.join(inh) + ') - may inherit targets/carries, NOT VERIFIED'); nv = True
            if abs(line - opn) >= 2 and st != 'anytime_td':
                flags.append(f'CHANGE: DK line moved {opn:g} -> {line:g}')
            s26 = h[h.season == 2026]
            if proj is not None and len(s26) >= 3:   # card.role_check rule (Nov 26), as written
                sa, l3 = float(s26[st].fillna(0).mean()), float(s26[st].fillna(0).tail(3).mean()); hi, lo = max(sa, l3), min(sa, l3)
                if (hi <= 0 and proj > 0) or proj > 1.5 * hi or (lo > 0 and proj < 0.67 * lo):
                    flags.append(f'ROLE CHECK: projection {proj:.1f} vs {sa:.1f}/game season, {l3:.1f} last 3 - NOT VERIFIED'); nv = True
                vol = (s26.targets if st in ('receiving_yards', 'receptions') else s26.carries if st == 'rushing_yards' else None)
                if vol is not None and (vol.fillna(0) == 0).mean() > 0.25:
                    flags.append(f'ROLE CHECK: no {"target" if st != "rushing_yards" else "carry"} in {(vol.fillna(0) == 0).mean():.0%} of games - NOT VERIFIED'); nv = True
            elif st != 'anytime_td' and len(s26) < 3:
                flags.append('ROLE CHECK: fewer than 3 games this season - NOT VERIFIED'); nv = True
            if st == 'anytime_td':
                side, ch = 'Yes', p
            else:
                side, ch = ('Over', p) if p >= 0.5 else ('Under', 1 - p)
            if qbo:   # Chris, Nov 29 (option 3): starting QB Out -> only RB rushing OVERS allowed; everything else on the team NOT VERIFIED
                if st == 'rushing_yards' and pos in ('RB', 'FB') and side == 'Over':
                    flags.append(f"{team} starting QB {qbo[0][3:]}: RB rushing Over allowed (Chris's rule; history 2014-26 with a backup QB: "
                                 "RB rush yds -1% to -5% vs own avg, Over hit 37% vs 38% - not a tested edge)")
                elif st == 'rushing_yards' and pos in ('RB', 'FB'):
                    flags.append(f"{team} starting QB {qbo[0][3:]}: RB rushing Under contradicts Chris's read - NOT VERIFIED"); nv = True
                else:
                    flags.append(f"{team} starting QB {qbo[0][3:]} - starter unknown, NOT VERIFIED"); nv = True
            if gf['bad'] and side == 'Over' and st in ('passing_yards', 'receiving_yards', 'receptions'):
                flags.append('bad weather - Over NOT VERIFIED'); nv = True
            if st != 'anytime_td' and ch - BE110 >= 0.15:
                flags.append('TOO GOOD TO BE TRUE (15+ pts over -110 break-even) - NOT VERIFIED'); nv = True
            cands.append(dict(game=gk, team=team, player=nm, stat=st, line=line, side=side, chance=ch, fair=fair(ch), proj=proj,
                              nv=nv, flags=flags, out=stt in OUT))
        C = pd.DataFrame(cands)
        if C.empty:
            print("  no DK props matched to players in the data\n"); continue
        C['edge'] = np.where(C.stat == 'anytime_td', np.nan, C.chance - BE110)
        ou = C[(C.stat != 'anytime_td') & ~C.out].sort_values('edge', ascending=False)
        # PROP PLAYS: best verified edges, at most 3 per game, never two from the same team (bet cap)
        plays, teams = [], set()
        for _, r in ou[~ou.nv].iterrows():
            if r.team in teams or r.edge <= 0:
                continue
            plays.append(r); teams.add(r.team)
            if len(plays) == 2:
                break
        for r in plays:
            print(f"  >> PROP PLAY  {r.player} ({r.team}) {r.side} {r.line:g} {SHORT[r.stat]}: model {r.chance:.0%}, fair price {r.fair}"
                  f"{f', projection {r.proj:.1f}' if r.proj is not None else ''}  LEAN" + (f"  [{'; '.join(r['flags'])}]" if r['flags'] else ''))
            picks_all.append(r)
        if not plays:
            print("  >> PROP PLAY: none passed the checks with the model above the -110 break-even - see the list")
        print("  all DK lines (model side, chance, fair price; * = NOT VERIFIED):")
        for _, r in C.sort_values(['stat', 'chance'], ascending=[True, False]).iterrows():
            if r['out']:
                print(f"     {r.player:24s} {r.team:3s} {SHORT[r.stat]:10s} - {r['flags'][0]}"); continue
            print(f"   {'*' if r.nv else ' '} {r.player:24s} {r.team:3s} {SHORT[r.stat]:10s} {r.side:5s} {r.line:5g}  {r.chance:4.0%}  fair {r.fair:>5s}"
                  + (f"  proj {r.proj:5.1f}" if r.proj is not None else '           ') + (f"  {'; '.join(f for f in r['flags'])}" if r['flags'] else ''))
        print()
        rows_all += cands
    A = pd.DataFrame(rows_all)
    if len(A):
        ou_ = A[(A.stat != 'anytime_td') & ~A.out]
        sh = (ou_.side == 'Over').mean()
        print(f"BIAS CHECK (rule 7b): model side is Over on {sh:.0%} of {len(ou_)} DK prop lines" + ('  << past 65% one way' if max(sh, 1 - sh) > 0.65 else ''))
        if picks_all:
            pa = pd.DataFrame(picks_all); print(f"PROP PLAYS: {len(pa)} - {(pa.side == 'Over').sum()} Overs / {(pa.side == 'Under').sum()} Unders")
        A = A.assign(logged_at=now.isoformat(timespec='seconds'), result=None, flags=A['flags'].map('; '.join), play=False)
        if picks_all:
            key = {(r.player, r.stat) for r in picks_all}
            A['play'] = [(p_, s_) in key for p_, s_ in zip(A.player, A.stat)]
        os.makedirs(os.path.dirname(LOG), exist_ok=True)
        if os.path.exists(LOG):
            old = pd.read_csv(LOG)
            if 'exclude' in old:   # games Chris excluded from the model record stay excluded: never overwritten by a re-run
                ex = set(old[old.exclude.fillna('').ne('') & old.logged_at.str[:10].eq(now.strftime('%Y-%m-%d'))].game)
                A = A[~A.game.isin(ex)]
            old = old[~old.game.isin(set(A.game)) | old.logged_at.str[:10].ne(now.strftime('%Y-%m-%d'))]
            A = pd.concat([old, A], ignore_index=True)
        A.to_csv(LOG, index=False)


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--week', type=int, required=True); ap.add_argument('--card'); ap.add_argument('--games')
    a = ap.parse_args()
    main(a.week, a.card, set(a.games.split(',')) if a.games else None)
