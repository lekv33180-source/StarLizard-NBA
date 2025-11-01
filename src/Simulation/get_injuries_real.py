# -*- coding: utf-8 -*-
"""
get_injuries_real.py
Blessures/absences ESPN (jour J).
"""
import argparse, requests, pandas as pd
from pathlib import Path

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--date", required=True)
    p.add_argument("--out", required=True)
    a = p.parse_args()

    url = "https://site.web.api.espn.com/apis/site/v2/sports/basketball/nba/athletes/injuries"
    r = requests.get(url, timeout=20); r.raise_for_status()
    js = r.json()

    rows=[]
    for team in js.get("teams", []):
        tname = team.get("team",{}).get("displayName")
        for item in team.get("injuries", []):
            p = item.get("athlete",{})
            rows.append({
                "team": tname,
                "player": p.get("displayName"),
                "status": item.get("status"),
                "type": item.get("type",""),
                "date": item.get("date","")
            })

    df = pd.DataFrame(rows)
    if df.empty:
        print("⚠️ Aucune blessure listée (ESPN) pour aujourd’hui.")
    out = Path(a.out); out.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(out, index=False)
    print(f"✅ Injuries sauvegardées -> {out} ({len(df)} lignes)")

if __name__=="__main__":
    main()
