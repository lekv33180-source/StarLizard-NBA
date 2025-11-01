# -*- coding: utf-8 -*-
"""
predict_team_perf.py — projections équipe (PACE, OffRtg, DefRtg, score attendu)
Entrées:
  data/raw/games_today.csv
  data/raw/team_ratings.csv  (OffRtg/DefRtg/Pace 2025-26 ; fallback neutre si absent)
Sortie:
  data/processed/projected_team_stats.csv
"""
import argparse, os, datetime as dt
import pandas as pd
import numpy as np

RAW = "data/raw"
PRO = "data/processed"
OUT = os.path.join(PRO,"projected_team_stats.csv")

BASE_PACE=98.0
BASE_OFF =114.0
BASE_DEF =114.0

def safe_read_csv(p):
    if not os.path.exists(p): return pd.DataFrame()
    try: return pd.read_csv(p)
    except: return pd.read_csv(p, encoding="utf-8", engine="python")

def load_ratings():
    df = safe_read_csv(os.path.join(RAW,"team_ratings.csv"))
    if df.empty:
        # fabriquer baseline neutre
        return pd.DataFrame(columns=["TEAM","PACE","OFF_RATING","DEF_RATING"])
    # colonnes souples
    t = next((c for c in df.columns if c.upper() in ("TEAM","TEAM_NAME")), "TEAM")
    pace = next((c for c in df.columns if "PACE" in c.upper()), None)
    off  = next((c for c in df.columns if "OFF"  in c.upper()), None)
    dff  = next((c for c in df.columns if "DEF"  in c.upper()), None)
    out = df.rename(columns={t:"TEAM", pace:"PACE", off:"OFF_RATING", dff:"DEF_RATING"})
    for c,val in (("PACE",BASE_PACE),("OFF_RATING",BASE_OFF),("DEF_RATING",BASE_DEF)):
        if c not in out.columns: out[c]=val
    return out[["TEAM","PACE","OFF_RATING","DEF_RATING"]]

def project(date_str: str):
    games = safe_read_csv(os.path.join(RAW,"games_today.csv"))
    ratings = load_ratings()
    if games.empty:
        return pd.DataFrame(columns=["game_id","home_team","away_team","pace","home_score","away_score","date"])
    # join par nom d’équipe
    def _get(team):
        r = ratings[ratings["TEAM"].str.upper()==team.upper()]
        if r.empty: return pd.Series({"PACE":BASE_PACE,"OFF_RATING":BASE_OFF,"DEF_RATING":BASE_DEF})
        return r.iloc[0][["PACE","OFF_RATING","DEF_RATING"]]
    rows=[]
    for _,g in games.iterrows():
        h = _get(g["home_team"])
        a = _get(g["away_team"])
        pace = float(h["PACE"]+a["PACE"])/2.0
        # score attendu via simple formule : (OffRtg adversaire vs DefRtg opposant) * pace_factor
        pace_factor = pace/100.0
        home_score = (h["OFF_RATING"]*(a["DEF_RATING"]/BASE_DEF))*pace_factor
        away_score = (a["OFF_RATING"]*(h["DEF_RATING"]/BASE_DEF))*pace_factor
        rows.append({
            "game_id": g["game_id"],
            "home_team": g["home_team"],
            "away_team": g["away_team"],
            "pace": round(pace,2),
            "home_score": round(home_score,1),
            "away_score": round(away_score,1),
            "date": date_str
        })
    return pd.DataFrame(rows)

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--date", default=dt.datetime.utcnow().date().isoformat())
    ap.add_argument("--season", default="2025-26")
    ap.add_argument("--out", default=OUT)
    args=ap.parse_args()
    os.makedirs(PRO, exist_ok=True)
    df=project(args.date)
    df.to_csv(args.out, index=False)
    print(f"[OK] Projections équipes -> {os.path.abspath(args.out)} ({len(df)} lignes)")

if __name__=="__main__":
    main()
