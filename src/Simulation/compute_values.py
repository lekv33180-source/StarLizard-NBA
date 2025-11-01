import pandas as pd
import numpy as np
import os

# === Chargement des fichiers nécessaires ===
base_path = "C:/Users/killian/Desktop/Projet Lizard NBA/data/processed"

teams_path = os.path.join(base_path, "final_team_profiles.csv")
odds_path = os.path.join(base_path, "odds_today.csv")  # À remplacer par les vraies cotes récupérées
output_path = os.path.join(base_path, "bets_final.csv")

print("📊 Chargement des données d'équipes et de cotes...")

teams = pd.read_csv(teams_path)
if os.path.exists(odds_path):
    odds = pd.read_csv(odds_path)
else:
    # Simulation si fichier inexistant
    print("⚠️ Aucune cote trouvée, simulation temporaire des matchs du jour...")
    odds = pd.DataFrame({
        "MATCHUP": [
            "Denver Nuggets vs Houston Rockets",
            "Milwaukee Bucks vs Boston Celtics",
            "Golden State Warriors vs Dallas Mavericks",
            "Los Angeles Lakers vs Phoenix Suns"
        ],
        "ODDS_HOME": [1.65, 1.80, 1.95, 1.70],
        "ODDS_AWAY": [2.20, 2.00, 1.85, 2.10]
    })

# === Simulation des prédictions (basée sur GLOBAL_RATING) ===
print("⚙️ Calcul des probabilités de victoire selon les ratings...")

def predict_game(row):
    home_team, away_team = row["MATCHUP"].split(" vs ")
    home_rating = teams.loc[teams["TEAM_NAME"] == home_team, "GLOBAL_RATING"].values[0]
    away_rating = teams.loc[teams["TEAM_NAME"] == away_team, "GLOBAL_RATING"].values[0]
    diff = home_rating - away_rating
    prob_home = 50 + diff / 2
    prob_home = np.clip(prob_home, 0, 100)
    return prob_home, 100 - prob_home

odds[["PRED_HOME", "PRED_AWAY"]] = odds.apply(lambda r: pd.Series(predict_game(r)), axis=1)

# === Calcul de la Value Bet ===
odds["VALUE_HOME"] = odds["PRED_HOME"] - (100 / odds["ODDS_HOME"])
odds["VALUE_AWAY"] = odds["PRED_AWAY"] - (100 / odds["ODDS_AWAY"])

odds["RECO_HOME"] = np.where(odds["VALUE_HOME"] > 2, "Bet HOME", "X")
odds["RECO_AWAY"] = np.where(odds["VALUE_AWAY"] > 2, "Bet AWAY", "X")

# === Sauvegarde ===
odds.to_csv(output_path, index=False)
print(f"✅ Analyse complète — résultats enregistrés dans : {output_path}")
print(odds[["MATCHUP", "PRED_HOME", "ODDS_HOME", "PRED_AWAY", "ODDS_AWAY", "VALUE_HOME", "VALUE_AWAY", "RECO_HOME", "RECO_AWAY"]])
