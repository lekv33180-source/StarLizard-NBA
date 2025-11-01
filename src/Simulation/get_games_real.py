# -*- coding: utf-8 -*-
"""
get_games_real.py
Calendrier jour J (réel) via ESPN scoreboard.
"""
import argparse, requests, pandas as pd
from pathlib import Path

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--date", required=True)  # YYYY-MM-DD
    p.add_argument("--out", required=True)
    a = p.parse_args()

    url = "https://site.web.api.espn.com/apis/site/v2/sports/basketball/nba/scoreboard"
    r = requests.get(url, params={"dates": a.date.replace("-","")}, timeout=20)
    r.raise_for_status()
    js = r.json()

    rows=[]
    for ev in js.get("events", []):
        comp = ev["competitions"][0]
        teams = comp["competitors"]
        home = next(t for t in teams if t["homeAway"]=="home")["team"]["displayName"]
        away = next(t for t in teams if t["homeAway"]=="away")["team"]["displayName"]
        start = comp.get("date")
        rows.append({"home_team":home, "away_team":away, "start_time":start})

    df = pd.DataFrame(rows)
    if df.empty:
        raise SystemExit("Aucun match trouvé pour cette date (réel).")

    out = Path(a.out); out.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(out, index=False)
    print(f"✅ {len(df)} matchs enregistrés -> {out}")

if __name__=="__main__":
    main()
