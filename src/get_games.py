# ===============================================
# Script : get_games.py
# Description : Télécharge les matchs NBA du jour
# Auteur : Projet Lizard NBA 🦎
# ===============================================

from nba_api.stats.endpoints import scoreboardv2
import pandas as pd
from datetime import date
import os
import time

def get_games_of_day(target_date=None):
    """Télécharge les matchs NBA d'une date donnée et les enregistre en CSV"""
    try:
        # Si aucune date n'est donnée, on prend aujourd'hui
        if target_date is None:
            target_date = date.today().strftime("%Y-%m-%d")

        print(f"📅 Téléchargement des matchs NBA du {target_date}...")

        # On interroge l'API NBA
        games = scoreboardv2.ScoreboardV2(game_date=target_date)
        games_df = games.game_header.get_data_frame()

        # On crée le dossier data/raw s’il n’existe pas
        raw_path = os.path.join("..", "data", "raw")
        os.makedirs(raw_path, exist_ok=True)

        # Nom du fichier de sortie
        file_name = f"games_{target_date}.csv"
        full_path = os.path.join(raw_path, file_name)

        # On enregistre le CSV
        games_df.to_csv(full_path, index=False)

        print(f"✅ {len(games_df)} matchs téléchargés et enregistrés dans : {full_path}")

        # Petite pause pour ne pas spammer l'API
        time.sleep(2)
        return games_df

    except Exception as e:
        print("❌ Erreur pendant le téléchargement :", e)
        return None


# Lancement automatique si tu exécutes ce fichier directement
if __name__ == "__main__":
    get_games_of_day()
