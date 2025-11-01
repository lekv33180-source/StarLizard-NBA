# -*- coding: utf-8 -*-
"""
predict_team_perf_real.py
Projections d’équipes basées sur ratings réels 2025-26
"""
import argparse
import pandas as pd
from pathlib import Path
import math

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "data" / "raw"
PRO = ROOT / "data" / "processed"

def elo_prob(a, b):
    from math import erf, sqrt
    return 0.5 * (1 + erf((a - b) / (12 * sqrt(2))))

def project_match(home, away, ratings):
    h = ratings[ratings["TEAM_NAME"].str.upper() == home.upper()].iloc[0]
    a = ratings[ratings["TEAM_NAME"].str.upper() == away.upper()].iloc[0]
    pace = (h["PACE"] + a["PACE"]) / 2
    home_score = pace * h["OFF_RATING"] / 100
    away_score = pace * a["OFF_RATING"] / 100
    p_home = elo_prob(home_score, away_score)
    return home_score, away_score, p_home

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--season", default="2025-26")
    parser.add_argument("--date", default="today")
    parser.add_argument("--out", default=str(PRO / "projected_team_stats.csv"))
    args = parser.parse_args()

    games = pd.read_csv(RAW / "games_today.csv")
    ratings = pd.read_csv(RAW / "team_ratings.csv")

    rows = []
    for _, g in games.iterrows():
        try:
            hs, as_, p = project_match(g["home_team"], g["away_team"], ratings)
            rows.append({
                "date": args.date,
                "season": args.season,
                "home_team": g["home_team"],
                "away_team": g["away_team"],
                "proj_home": round(hs, 1),
                "proj_away": round(as_, 1),
                "prob_home": round(p * 100, 2),
                "prob_away": round((1 - p) * 100, 2)
            })
        except Exception as e:
            print(f"[WARN] match ignoré {g['home_team']} vs {g['away_team']} : {e}")

    out = Path(args.out)
    out.parent.mkdir(exist_ok=True, parents=True)
    pd.DataFrame(rows).to_csv(out, index=False)
    print(f"✅ projected_team_stats.csv sauvegardé ({len(rows)} matchs)")

if __name__ == "__main__":
    main()
