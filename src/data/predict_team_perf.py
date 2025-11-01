import os, pandas as pd, numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
PRO = os.path.join(ROOT, "data", "processed")

def main():
    path = os.path.join(PRO, "games_today_features.csv")
    if not os.path.exists(path):
        print("[ERREUR] games_today_features.csv manquant")
        return

    games = pd.read_csv(path)
    if not len(games):
        print("[WARN] Aucun match aujourd'hui")
        return

    games["proj_home_pts"] = (games["OFF_RATING"].astype(float) * games["PACE"].astype(float)) / 100
    games["proj_away_pts"] = (games["DEF_RATING"].astype(float) * games["PACE"].astype(float)) / 100
    games.to_csv(os.path.join(PRO, "projected_games.csv"), index=False)
    print("[OK] projected_games.csv généré")

if __name__ == "__main__":
    main()
