# -*- coding: utf-8 -*-
"""
predict_team_perf_real.py
Projections d'équipes basées sur OFF_RATING / DEF_RATING / PACE réels (2025-26 par défaut)
Entrées:
  - data/raw/games_today.csv (home_team, away_team[, game_id])
  - data/raw/team_ratings.csv (réel, issu de collect_real_team_data.py)
Sortie:
  - data/processed/projected_team_stats.csv
"""
import argparse
from pathlib import Path
import pandas as pd
import math

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "data" / "raw"
PRO = ROOT / "data" / "processed"

def _load_csv(path: Path, required_cols: list[str]) -> pd.DataFrame:
    df = pd.read_csv(path)
    missing = [c for c in required_cols if c not in df.columns]
    if missing:
        raise KeyError(f"Colonnes manquantes dans {path.name}: {missing}")
    return df

def elo_prob(a, b, scale=12.0):
    # approx proba via normal CDF (écart / écart-type ~ 12 pts)
    try:
        from math import erf, sqrt
        return 0.5 * (1 + erf((a - b) / (scale * math.sqrt(2))))
    except Exception:
        # fallback cohérent
        diff = max(min((a-b)/scale, 8), -8)
        return 1/(1+math.exp(-diff))

def project_scores(game_row, team_df, league_avgs):
    ht = str(game_row["home_team"]).strip()
    at = str(game_row["away_team"]).strip()

    h = team_df.loc[team_df["TEAM_NAME"].str.upper()==ht.upper()]
    a = team_df.loc[team_df["TEAM_NAME"].str.upper()==at.upper()]
    if h.empty or a.empty:
        raise ValueError(f"Equipe introuvable (h:{ht}, a:{at}) dans team_ratings.csv")

    h = h.iloc[0]; a = a.iloc[0]

    # Possessions attendues (moyenne des PACE, petit boost domicile)
    poss = ((h["PACE"] + a["PACE"]) / 2.0) * 0.98  # léger resserrage
    poss *= 1.02  # home-court boost sur rythme

    # Offensive rating attendu (pondération simple vs défense adverse + moyenne de ligue)
    h_or = 0.5 * h["OFF_RATING"] + 0.4 * (100 - a["DEF_RATING"]) + 0.1 * league_avgs["OFF_RATING"]
    a_or = 0.5 * a["OFF_RATING"] + 0.4 * (100 - h["DEF_RATING"]) + 0.1 * league_avgs["OFF_RATING"]

    # Ajustement home-court avantage ~ +1.5 pts /100 poss
    h_or += 1.5

    proj_home = poss * h_or / 100.0
    proj_away = poss * a_or / 100.0

    # proba issue de l'écart projeté
    p_home = elo_prob(proj_home, proj_away)
    p_away = 1 - p_home

    return proj_home, proj_away, poss, p_home, p_away

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--season", default="2025-26")
    ap.add_argument("--date", default="today")
    ap.add_argument("--games", default=str(RAW / "games_today.csv"))
    ap.add_argument("--ratings", default=str(RAW / "team_ratings.csv"))
    ap.add_argument("--out", default=str(PRO / "projected_team_stats.csv"))
    args = ap.parse_args()

    games = _load_csv(Path(args.games), ["home_team","away_team"])
    teams = _load_csv(Path(args.ratings),
                      ["TEAM_NAME","OFF_RATING","DEF_RATING","PACE"])
    # moyennes ligue
    league_avgs = {
        "OFF_RATING": teams["OFF_RATING"].mean(),
        "DEF_RATING": teams["DEF_RATING"].mean(),
        "PACE": teams["PACE"].mean()
    }

    rows = []
    for _, g in games.iterrows():
        ph, pa, poss, p_home, p_away = project_scores(g, teams, league_avgs)
        rows.append({
            "game_id": g.get("game_id", ""),
            "date": args.date,
            "season": args.season,
            "home_team": g["home_team"],
            "away_team": g["away_team"],
            "possessions_est": round(poss, 2),
            "proj_home": round(ph, 2),
            "proj_away": round(pa, 2),
            "prob_home": round(p_home*100, 2),
            "prob_away": round(p_away*100, 2)
        })

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(rows).to_csv(out, index=False)
    print(f"✅ Projections équipes sauvegardées -> {out}")

if __name__ == "__main__":
    main()
