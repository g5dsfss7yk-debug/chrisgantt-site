"""Log Chris's LIVE bets (#2) and game-day READS (#3) into core/picks/log.csv (Chris, Dec 4: "Do all three").
Graded from ESPN finals by core/scoreboard.py (record + profit per $1 at the logged price). Card re-runs never replace them.

Live bet (placed after kickoff, at DK's live line):
  python core/log_entry.py live --game KC@LA --market spread --side home --line 3.5 --price -115 --stake 2 --note "Q2 7:12, KC 10-7"
Read (Chris's view BEFORE kickoff; line = the DK line when he said it):
  python core/log_entry.py read --game KC@LA --market total --side under --line 43.5 --note "two top-4 defenses"
market: spread | total | winner;  side: home | away (spread/winner), over | under (total).
The game's ESPN event id and kickoff come from the card's rows for that game in log.csv (or pass --league/--event/--kickoff)."""
import os, sys, argparse
from datetime import datetime, timezone
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
LOG = os.path.join(HERE, 'picks', 'log.csv')


def main(a):
    L = pd.read_csv(LOG, dtype={'event': str, 'result': object, 'label': object})
    g = L[L.game == a.game]
    league = a.league or (g.league.iloc[-1] if len(g) else None)
    event = a.event or (g.event.iloc[-1] if len(g) else None)
    kickoff = a.kickoff or (g.kickoff.iloc[-1] if len(g) else None)
    if not (league and event and kickoff):
        sys.exit(f"STOP: {a.game} is not on a card in log.csv - pass --league, --event and --kickoff")
    if a.market == 'total' and a.side not in ('over', 'under') or a.market != 'total' and a.side not in ('home', 'away'):
        sys.exit('STOP: side must be over/under for a total, home/away for a spread or winner')
    if a.market != 'winner' and a.line is None:
        sys.exit('STOP: a spread or total needs --line')
    teams = a.game.split('@')
    pick = (a.side.capitalize() if a.market == 'total' else teams[1] if a.side == 'home' else teams[0])
    now = datetime.now(timezone.utc)
    if a.kind == 'read' and pd.Timestamp(kickoff) <= now:
        print(f"NOTE: {a.game} kicked off at {kickoff} - this read is logged as made AFTER kickoff (shown in the label)")
    market = 'chris_read' if a.kind == 'read' else f'live_{a.market}'
    label = (f"Chris's read ({a.market}): " if a.kind == 'read' else f"LIVE ${a.stake:g}: ") + (a.note or '')
    if a.kind == 'read' and pd.Timestamp(kickoff) <= now:
        label += ' [after kickoff]'
    row = dict(league=league, event=event, kickoff=kickoff, game=a.game, market=market, side=a.side, pick=pick,
               line=a.line if a.market != 'winner' else None, price=a.price, label=label, model=None,
               logged_at=now.strftime('%Y-%m-%dT%H:%M:%S+00:00'), result=None)
    pd.concat([L, pd.DataFrame([row])], ignore_index=True).to_csv(LOG, index=False)
    print(f"logged {market}: {a.game} {pick} {'' if row['line'] is None else row['line']} ({a.price}) - {label}")


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('kind', choices=['live', 'read']); ap.add_argument('--game', required=True)
    ap.add_argument('--market', required=True, choices=['spread', 'total', 'winner']); ap.add_argument('--side', required=True)
    ap.add_argument('--line', type=float); ap.add_argument('--price', type=float); ap.add_argument('--stake', type=float, default=2.0)
    ap.add_argument('--note'); ap.add_argument('--league'); ap.add_argument('--event'); ap.add_argument('--kickoff')
    main(ap.parse_args())
