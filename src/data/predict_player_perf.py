import os, pandas as pd
from sklearn.ensemble import RandomForestRegressor

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
PRO = os.path.join(ROOT, "data", "processed")

def main():
    path = os.path.join(PRO, "players_today_features.csv")
    if not os.path.exists(path):
        print("[ERREUR] players_today_features.csv manquant")
        return

    df = pd.read_csv(path)
    if not len(df):
        print("[WARN] Aucune donnée joueur")
        return

    feats = [c for c in df.columns if "_r10" in c]
    if not feats:
        print("[WARN] Pas assez de features")
        return

    model = RandomForestRegressor(n_estimators=200, random_state=42)
    X = df[feats].fillna(0)
    y = df["PTS_r10"].fillna(0)
    model.fit(X, y)
    df["proj_pts"] = model.predict(X)
    df.to_csv(os.path.join(PRO, "projected_player_stats.csv"), index=False)
    print("[OK] projected_player_stats.csv généré")

if __name__ == "__main__":
    main()
