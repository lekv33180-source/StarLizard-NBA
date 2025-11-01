# ===============================================
# Script : get_boxscores.py
# Description : Télécharge les statistiques joueurs (boxscores) pour les matchs du jour
# Auteur : Projet Lizard NBA 🦎
# ===============================================

from nba_api.stats.endpoints import boxscoretraditionalv2
import pandas as pd
import os
import time

def get_boxscores_from_games(games_csv_path):
    """Télécharge les statistiques joueurs pour tous les matchs listés dans le fichier games_*.csv"""
    try:
        # Lecture du fichier de matchs
        games_df = pd.read_csv(games_csv_path)
        game_ids = games_df["GAME_ID"].unique()

        print(f"📊 {len(game_ids)} matchs trouvés dans {games_csv_path}")

        # Dossier de sauvegarde
        raw_path = os.path.join("..", "data", "raw")
        os.makedirs(raw_path, exist_ok=True)

        # Pour chaque match → télécharger le boxscore
        for gid in game_ids:
            print(f"🔄 Téléchargement du boxscore pour le match {gid}...")
            try:
                # Requête à l'API
                box = boxscoretraditionalv2.BoxScoreTraditionalV2(game_id=str(gid))
                
                # Vérification que des données existent
                if not hasattr(box, "player_stats"):
                    print(f"⚠️ Pas encore de données disponibles pour le match {gid}")
                    continue

                box_df = box.player_stats.get_data_frame()

                if box_df.empty:
                    print(f"⚠️ Pas encore de stats publiées pour le match {gid}")
                    continue

                # Enregistrement
                output_file = f"boxscore_{gid}.csv"
                full_path = os.path.join(raw_path, output_file)
                box_df.to_csv(full_path, index=False)

                print(f"✅ Stats enregistrées dans : {full_path}")

            except Exception as e:
                print(f"❌ Erreur sur le match {gid} :", e)

            # Pause pour éviter le spam API
            time.sleep(2)

        print("\n🏁 Tous les boxscores disponibles ont été téléchargés avec succès !")

    except Exception as e:
        print("❌ Erreur générale pendant le téléchargement :", e)


# Lancement automatique si tu exécutes ce fichier directement
if __name__ == "__main__":
    # Mets ici la date de ton fichier de matchs (ajuste selon le jour que tu veux)
    games_csv_path = os.path.join("..", "data", "raw", "games_2025-10-31.csv")
    get_boxscores_from_games(games_csv_path)
