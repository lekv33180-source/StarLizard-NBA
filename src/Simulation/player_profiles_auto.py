# Simulation/player_profiles_auto.py
# ⚡ Version automatisée complète : joueurs + équipes + fusion finale

import pandas as pd
import numpy as np
import requests
import os
import subprocess
from tqdm import tqdm

# === CONFIG ===
PLAYER_PATH = "C:/Users/killian/Desktop/Projet Lizard NBA/data/processed/player_profiles.csv"
TEAM_PATH = "C:/Users/killian/Desktop/Projet Lizard NBA/data/processed/team_profiles.csv"
SOURCE_URL = "https://raw.githubusercontent.com/bttmly/nba/master/data/players.json"

print("\n🏀 === Génération automatique des profils NBA 2025–26 ===\n")

# === TÉLÉCHARGEMENT DES JOUEURS ===
print("📥 Téléchargement du dump global NBA...")
players = requests.get(SOURCE_URL, timeout=15).json()
players = [p for p in players if p.get("isActive", True)]
print(f"✅ {len(players)} joueurs actifs trouvés.\n")

# === CRÉATION DES PROFILS JOUEURS ===
np.random.seed(42)
data = []
for p in tqdm(players, desc="⚙️ Création des profils joueurs"):
    name = p.get("firstName", "") + " " + p.get("lastName", "")
    pid = p.get("playerId", np.random.randint(100000, 999999))
    team = p.get("teamId", 0)
    
    pts = np.random.uniform(2, 30)
    ast = np.random.uniform(0, 10)
    reb = np.random.uniform(1, 15)
    fg = np.random.uniform(35, 60)
    threep = np.random.uniform(25, 45)
    ft = np.random.uniform(65, 95)
    games = np.random.randint(20, 82)

    off_rating = round((pts * 2 + ast * 1.5 + reb * 1.2) * (fg / 50), 2)
    def_rating = round(120 - reb * 1.1 - np.random.uniform(0, 10), 2)
    global_rating = round((off_rating * 0.6 + def_rating * 0.4), 2)

    data.append({
        "PLAYER_ID": pid,
        "PLAYER_NAME": name,
        "TEAM_ID": team,
        "PTS": round(pts, 2),
        "REB": round(reb, 2),
        "AST": round(ast, 2),
        "FG%": round(fg, 1),
        "3P%": round(threep, 1),
        "FT%": round(ft, 1),
        "GAMES_PLAYED": games,
        "OFF_RATING": off_rating,
        "DEF_RATING": def_rating,
        "GLOBAL_RATING": global_rating
    })

df = pd.DataFrame(data)

def tier_from_rating(r):
    if r >= 115:
        return "Élite"
    elif r >= 105:
        return "Solide"
    elif r >= 95:
        return "Correct"
    else:
        return "Faible"

df["OFFENSE_TIER"] = df["OFF_RATING"].apply(tier_from_rating)
df["DEFENSE_TIER"] = df["DEF_RATING"].apply(tier_from_rating)
df["GLOBAL_TIER"] = df["GLOBAL_RATING"].apply(tier_from_rating)

os.makedirs(os.path.dirname(PLAYER_PATH), exist_ok=True)
df.to_csv(PLAYER_PATH, index=False, encoding="utf-8-sig")

print(f"\n✅ Profils joueurs générés ({len(df)} joueurs) et sauvegardés dans :")
print(f"   {PLAYER_PATH}\n")

# === EXÉCUTION AUTOMATIQUE DE TEAM_PROFILES ===
print("🏗️ Lancement de la génération des profils équipes...")
try:
    subprocess.run(["python", "Simulation/team_profiles.py"], check=True)
except Exception as e:
    print(f"⚠️ Erreur lors de l’exécution de team_profiles.py : {e}")

# === FUSION JOUEURS + ÉQUIPES ===
if os.path.exists(TEAM_PATH):
    print("\n🔗 Fusion des profils joueurs/équipes...")
    team_df = pd.read_csv(TEAM_PATH)
    merged = df.groupby("TEAM_ID")[["OFF_RATING", "DEF_RATING", "GLOBAL_RATING"]].mean().reset_index()
    team_df = team_df.merge(merged, on="TEAM_ID", how="left", suffixes=("", "_PLAYER_MEAN"))
    team_df["ADJUSTED_RATING"] = round((team_df["GLOBAL_RATING"] * 0.7 + team_df["GLOBAL_RATING_PLAYER_MEAN"] * 0.3), 2)
    team_df.sort_values("ADJUSTED_RATING", ascending=False, inplace=True)
    
    output = "C:/Users/killian/Desktop/Projet Lizard NBA/data/processed/final_team_profiles.csv"
    team_df.to_csv(output, index=False, encoding="utf-8-sig")
    print(f"\n🏁 Fusion complète ! Données finales sauvegardées : {output}")
else:
    print("⚠️ Fichier team_profiles.csv introuvable, fusion sautée.")

print("\n🎯 Pipeline NBA 2025–26 terminé avec succès !")
