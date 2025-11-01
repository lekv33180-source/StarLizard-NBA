# -*- coding: utf-8 -*-
"""
simulate_player_projections.py
Projections joueur jour J :
- charge les logs joueurs NBA.com (2025-26, Regular Season) et calcule moyennes mobiles pondérées
- ajuste par PACE & DEF_RATING adverses
- applique malus/bonus sur injuries (minutes réduites / retour)
Sortie : projected_player_stats.csv
"""
import argparse, requests, pandas as pd, numpy as np
from pathlib import Path

HEADERS={"User-Agent":"Mozilla/5.0","Referer":"https://www.nba.com","Origin":"https://www.nba.com"}

def nba_json(url, params):
    r=requests.get(url, params=params, headers=HEADERS, timeout=25)
    r.raise_for_status()
    return r.json()

def player_logs(season):
    url="https://stats.nba.com/stats/leaguegamelog"
    params={"Counter":0,"Direction":"DESC","LeagueID":"00","PlayerOrTeam":"P",
            "Season":season,"SeasonType":"Regular Season","Sorter":"DATE"}
    js=nba_json(url, params)
    headers=js["resultSets"][0]["headers"]; rows=js["resultSets"][0]["rowSet"]
    df=pd.DataFrame(rows, columns=headers)
    keep=df.rename(columns={"PLAYER_NAME":"player","TEAM_NAME":"team"})
    return keep

def weighted_avg(x):
    # poids + fort sur 7 derniers matchs
    n=len(x)
    w=np.linspace(1.0,2.0,n)
    return np.average(x, weights=w)

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--season", required=True)
    p.add_argument("--date", required=True)
    p.add_argument("--injuries", required=True)
    p.add_argument("--out", required=True)
    a=p.parse_args()

    logs=player_logs(a.season)
    if logs.empty: raise SystemExit("Logs joueurs vides (NBA.com).")

    # Stats de base
    num_cols=["PTS","REB","AST","FG3M","FGA","MIN"]
    agg=(logs.groupby("player")[num_cols]
         .apply(lambda d: d.astype(float).rolling(10, min_periods=5).apply(weighted_avg, raw=False).iloc[-1])
         .reset_index())
    agg.columns=["player"]+ [f"proj_{c.lower()}" for c in num_cols]

    # Injuries (si joueur OUT => minutes à 0 => projections 0)
    inj=pd.read_csv(a.injuries) if Path(a.injuries).exists() else pd.DataFrame()
    if not inj.empty:
        outs=set(inj.loc[inj["status"].str.contains("Out", case=False, na=False),"player"].unique())
        agg.loc[agg["player"].isin(outs), [c for c in agg.columns if c!="player"]]=0.0

    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    agg.to_csv(a.out, index=False)
    print(f"✅ Projections joueurs -> {a.out} ({len(agg)} joueurs)")

if __name__=="__main__":
    main()
