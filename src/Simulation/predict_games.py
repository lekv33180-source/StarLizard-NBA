import pandas as pd
import numpy as np
import os

# === Définition des chemins ===
base_path = "C:/Users/killian/Desktop/Projet Lizard NBA/data/processed"
teams_path = os.path.join(base_path, "final_team_profiles.csv")
players_path = os.path.join(base_path, "player_profiles.csv")
values_path = os.path.join(base_path, "value_bets.csv")
output_path = os.path.join(base_path, "predicted_games.csv")

print("🏀 Lancement des prédictions NBA 2025–26...")

# === Chargement des datasets ===
try:
    teams = pd.read_csv(teams_path)
    players = pd.read_csv(players_path)
    values = pd.read_csv(values_path)
except FileNotFoundError as e:
    print(f"❌ Erreur : {e}")
    exit(1)

print(f"✅ {len(teams)} équipes, {len(players)} joueurs, {len(values)} matchs détectés.\n")

# === Détection automatique des noms de colonnes ===
team_column = next((c for c in players.columns if "TEAM" in c.upper()), None)
impact_column = next((c for c in players.columns if any(k in c.upper() for k in ["IMPACT", "RATING", "SCORE", "VALUE", "EFF"])), None)

if not team_column:
    print("❌ Aucune colonne d’équipe détectée dans player_profiles.csv !")
    print("Colonnes disponibles :", players.columns.tolist())
    exit(1)

if not impact_column:
    print("❌ Aucune colonne de performance joueur détectée !")
    print("Colonnes disponibles :", players.columns.tolist())
    exit(1)

print(f"✅ Colonne d’équipe détectée : {team_column}")
print(f"✅ Colonne de performance détectée : {impact_column}\n")

# === Fonction de simulation ===
def simulate_match(row):
    try:
        home_team, away_team = row["MATCHUP"].split(" vs ")
    except:
        return pd.Series({
            "HOME_TEAM": "Unknown", "AWAY_TEAM": "Unknown",
            "PROB_HOME": 50, "PROB_AWAY": 50,
            "SCORE_HOME": 0, "SCORE_AWAY": 0,
            "RECOMMENDATION": "ERROR"
        })

    home_data = teams.loc[teams["TEAM_NAME"] == home_team]
    away_data = teams.loc[teams["TEAM_NAME"] == away_team]

    if home_data.empty or away_data.empty:
        return pd.Series({
            "HOME_TEAM": home_team, "AWAY_TEAM": away_team,
            "PROB_HOME": 50, "PROB_AWAY": 50,
            "SCORE_HOME": 0, "SCORE_AWAY": 0,
            "RECOMMENDATION": "NO DATA"
        })

    # Ratings attaque/défense
    off_diff = float(home_data["OFF_RATING"].iloc[0]) - float(away_data["DEF_RATING"].iloc[0])
    def_diff = float(away_data["OFF_RATING"].iloc[0]) - float(home_data["DEF_RATING"].iloc[0])

    # Boost des meilleurs joueurs
    def player_boost(team_name):
        team_players = players[players[team_column] == team_name].sort_values(by=impact_column, ascending=False)
        if not team_players.empty:
            return team_players.head(3)[impact_column].mean()
        return 0

    home_boost = player_boost(home_team)
    away_boost = player_boost(away_team)

    # Calcul probabilité + scores
    total_diff = (off_diff - def_diff) + (home_boost - away_boost)
    prob_home = np.clip(50 + total_diff / 2, 0, 100)
    prob_away = 100 - prob_home

    score_home = int(100 + np.random.normal(total_diff / 2, 10))
    score_away = int(100 - np.random.normal(total_diff / 2, 10))

    if prob_home > 55:
        reco = "BET HOME"
    elif prob_away > 55:
        reco = "BET AWAY"
    else:
        reco = "NO BET"

    return pd.Series({
        "HOME_TEAM": home_team,
        "AWAY_TEAM": away_team,
        "PROB_HOME": round(prob_home, 2),
        "PROB_AWAY": round(prob_away, 2),
        "SCORE_HOME": score_home,
        "SCORE_AWAY": score_away,
        "RECOMMENDATION": reco
    })

print("⚙️ Simulation des matchs à venir...")
predictions = values.apply(simulate_match, axis=1)

# === Fusion et export ===
final = pd.concat([values, predictions], axis=1)
final.to_csv(output_path, index=False)

print(f"\n✅ Prédictions terminées — résultats enregistrés dans : {output_path}")
print(final[["MATCHUP", "PROB_HOME", "PROB_AWAY", "SCORE_HOME", "SCORE_AWAY", "RECOMMENDATION"]].head(10))
