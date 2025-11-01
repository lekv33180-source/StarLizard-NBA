import pandas as pd
import numpy as np
from tqdm import tqdm
import os

def predict_games():
    print("🏀 Génération des prédictions NBA en cours...")

    # 🔹 Vérification des fichiers nécessaires
    stats_path = "../data/processed/team_stats.csv"
    games_path = "../data/raw/games_2025-10-31.csv"
    context_path = "../data/processed/team_context.csv"
    output_path = "../data/processed/predictions.csv"

    for path in [stats_path, games_path, context_path]:
        if not os.path.exists(path):
            print(f"❌ Fichier manquant : {path}")
            return

    # Chargement des données
    df = pd.read_csv(stats_path)
    df_context = pd.read_csv(context_path)
    games = pd.read_csv(games_path)

    print("📊 Calcul de la force des équipes...")
    df["WL_numeric"] = df["WL"].map({"W": 1, "L": 0})
    team_strength = df.groupby("TEAM_NAME")[["PTS", "REB", "AST", "STL", "BLK", "PLUS_MINUS", "WL_numeric"]].mean()
    team_strength["team_strength"] = (
        0.25 * team_strength["PTS"]
        + 0.15 * team_strength["REB"]
        + 0.15 * team_strength["AST"]
        + 0.1 * team_strength["STL"]
        + 0.1 * team_strength["BLK"]
        + 0.15 * team_strength["PLUS_MINUS"]
        + 10 * team_strength["WL_numeric"]
    )
    team_strength.reset_index(inplace=True)

    # Ajout du contexte (forme, blessures, fatigue)
    df_full = team_strength.merge(df_context, on="TEAM_NAME", how="left")
    df_full["adjusted_strength"] = df_full["team_strength"] * df_full["total_adjustment"]

    print("🧩 Simulation des matchs...")
    predictions = []
    for _, row in tqdm(games.iterrows(), total=len(games)):
        home = row["HOME_TEAM_ID"]
        away = row["VISITOR_TEAM_ID"]

        # 🔎 On cherche les noms d’équipes à partir des IDs
        home_name = df[df["TEAM_ID"] == home]["TEAM_NAME"].values[0]
        away_name = df[df["TEAM_ID"] == away]["TEAM_NAME"].values[0]

        home_strength = df_full.loc[df_full["TEAM_NAME"] == home_name, "adjusted_strength"].values[0]
        away_strength = df_full.loc[df_full["TEAM_NAME"] == away_name, "adjusted_strength"].values[0]

        # ⚔️ Calcul des probabilités avec écart ajusté
        prob_home_win = home_strength / (home_strength + away_strength)
        prob_away_win = 1 - prob_home_win

        winner = home_name if prob_home_win > prob_away_win else away_name
        confidence = abs(prob_home_win - 0.5) * 2

        predictions.append({
            "home_team": home_name,
            "away_team": away_name,
            "predicted_winner": winner,
            "confidence": round(confidence, 3),
            "prob_home_win": round(prob_home_win, 3),
            "prob_away_win": round(prob_away_win, 3)
        })

    preds_df = pd.DataFrame(predictions)
    preds_df.to_csv(output_path, index=False)
    print(f"✅ Prédictions générées et enregistrées dans {output_path}")

if __name__ == "__main__":
    predict_games()
