# ==============================================
# 📊 PLAYER PROFILES - NBA 2025-26
# Version FINALE (sécurisée, cache local, auto-retry, anti-freeze)
# ==============================================

import os
import time
import random
import pandas as pd
import requests
from tqdm import tqdm
from nba_api.stats.static import players
from nba_api.stats.endpoints import PlayerGameLog

# =========================
# CONFIGURATION GLOBALE
# =========================
SEASON = "2025-26"
CACHE_PATH = "C:/Users/killian/Desktop/Projet Lizard NBA/data/cache_player_logs/"
OUTPUT_PATH = "C:/Users/killian/Desktop/Projet Lizard NBA/data/processed/player_profiles.csv"
os.makedirs(CACHE_PATH, exist_ok=True)

# =========================
# FONCTION DE REQUÊTE SÉCURISÉE
# =========================
def safe_player_log(player_id, season, retries=3):
    """Récupère les logs d’un joueur avec retry automatique et gestion d’erreurs"""
    for attempt in range(retries):
        try:
            gamelog = PlayerGameLog(player_id=player_id, season=season, timeout=10)
            df = gamelog.get_data_frames()[0]
            if not df.empty:
                return df
        except requests.exceptions.Timeout:
            print(f"⏳ Timeout pour {player_id}, tentative {attempt + 1}/{retries}...")
            time.sleep(3)
        except Exception as e:
            print(f"⚠️ Erreur {type(e).__name__} pour {player_id}: {e}")
            time.sleep(3)
    print(f"❌ Échec définitif pour {player_id}")
    return pd.DataFrame()

# =========================
# RÉCUPÉRATION DE LA LISTE DES JOUEURS
# =========================
print(f"\n📥 Récupération du master joueurs NBA ({SEASON})...")
all_players = players.get_active_players()
print(f"🔹 {len(all_players)} joueurs actifs trouvés.")

# =========================
# TRAITEMENT PRINCIPAL
# =========================
player_data = []
total_players = len(all_players)

print(f"\n🧮 Téléchargement des game logs et génération des profils...")
for idx, player in enumerate(tqdm(all_players, total=total_players, ncols=100)):
    player_id = player["id"]
    player_name = player["full_name"]
    cache_file = f"{CACHE_PATH}{player_id}.csv"

    # Si déjà dans le cache, on le charge
    if os.path.exists(cache_file):
        logs = pd.read_csv(cache_file)
    else:
        logs = safe_player_log(player_id, SEASON)
        if logs.empty:
            continue
        logs.to_csv(cache_file, index=False)
        time.sleep(random.uniform(1.5, 2.5))  # pause anti-blocage API

    # Si toujours vide, on passe
    if logs.empty:
        continue

    # =========================
    # CALCUL DES STATS MOYENNES DU JOUEUR
    # =========================
    numeric_cols = ["PTS", "REB", "AST", "STL", "BLK", "TOV", "FG_PCT", "FG3_PCT", "FT_PCT"]
    for col in numeric_cols:
        if col in logs.columns:
            logs[col] = pd.to_numeric(logs[col], errors="coerce")

    avg_stats = {
        "PLAYER_ID": player_id,
        "PLAYER_NAME": player_name,
        "GP": len(logs),
        "PTS": logs["PTS"].mean(),
        "REB": logs["REB"].mean(),
        "AST": logs["AST"].mean(),
        "STL": logs["STL"].mean(),
        "BLK": logs["BLK"].mean(),
        "TOV": logs["TOV"].mean(),
        "FG_PCT": logs["FG_PCT"].mean(),
        "FG3_PCT": logs["FG3_PCT"].mean(),
        "FT_PCT": logs["FT_PCT"].mean(),
    }

    player_data.append(avg_stats)

    # Sauvegarde partielle tous les 25 joueurs
    if (idx + 1) % 25 == 0:
        partial_path = "C:/Users/killian/Desktop/Projet Lizard NBA/data/processed/player_profiles_partial.csv"
        pd.DataFrame(player_data).to_csv(partial_path, index=False)
        print(f"💾 Sauvegarde intermédiaire ({idx + 1}/{total_players} joueurs traités)")

# =========================
# EXPORT FINAL
# =========================
df_players = pd.DataFrame(player_data)
df_players = df_players.sort_values(by="PTS", ascending=False).reset_index(drop=True)
df_players.to_csv(OUTPUT_PATH, index=False)

print("\n✅ Profils joueurs NBA générés et sauvegardés avec succès !")
print(f"📁 Fichier final : {OUTPUT_PATH}")
print(f"🧠 Joueurs traités : {len(df_players)}")
print("\n⚡ Prochain lancement ultra-rapide grâce au cache local !")

