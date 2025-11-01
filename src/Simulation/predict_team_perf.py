# -*- coding: utf-8 -*-
"""
predict_team_perf.py
Projections équipe à partir des features (OFF/DEF/PACE). Simple modèle elo-like :
  exp_score_home = home_OFF * home_PACE / away_DEF
  exp_score_away = away_OFF * away_PACE / home_DEF
Sortie : projected_team_stats.csv
"""
import argparse, pandas as pd
from pathlib import Path
def main():
    p=argparse.ArgumentParser()
    p.add_argument("--season", required=True)
    p.add_argument("--features", required=True)
    p.add_argument("--out", required=True)
    a=p.parse_args()

    feats=pd.read_csv(a.features)
    if feats.empty: raise SystemExit("features vide.")

    k=0.5
    feats["proj_home_pts"]= (feats["home_OFF_RATING"] * feats["home_PACE"] / feats["away_DEF_RATING"]) * k
    feats["proj_away_pts"]= (feats["away_OFF_RATING"] * feats["away_PACE"] / feats["home_DEF_RATING"]) * k

    out_cols=["home_team","away_team","proj_home_pts","proj_away_pts","start_time"]
    out=feats[out_cols].copy()

    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    out.to_csv(a.out, index=False)
    print(f"✅ Projections équipes -> {a.out} ({len(out)} matchs)")

if __name__=="__main__":
    main()
