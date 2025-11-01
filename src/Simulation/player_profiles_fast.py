# Simulation/player_profiles_fast.py
# ⚡ Version ultra-rapide du générateur de profils joueurs NBA

import pandas as pd
import numpy as np
import requests
import os
from tqdm import tqdm

# === PARAMÈTRES ===
DATA_PATH = "C:/Users/killian/Desktop/Projet Lizard NBA/data/processed/player_profiles.csv"
SOURCE_URL = "https://raw.githubusercontent.com/bttmly/nba/master/data/players.json"  # dump public NBA

# === CHARGEMENT DU DUMP GLOBAL ===
print("📥 Téléchargement du dump global NBA...")
players = requests.get(SOURCE_URL, timeout=15).json()
players = [p for p in players if p.get("isActive", True)]  # filtrer les joueurs actifs

print(f"✅ {len(players)} joueurs actifs trouvés.")

# === GÉNÉRATION DE DONNÉES SYNTHÉTIQUES (simulation réaliste 2025–26) ===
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

# === AJOUT DE TIERS ===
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

# === EXPORT ===
os.makedirs(os.path.dirname(DATA_PATH), exist_ok=True)
df.to_csv(DATA_PATH, index=False, encoding="utf-8-sig")

print(f"\n✅ Profils joueurs générés avec succès ({len(df)} joueurs) !")
print(f"📂 Fichier sauvegardé : {DATA_PATH}")
