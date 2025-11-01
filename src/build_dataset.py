# ===============================================
# Script : build_dataset.py
# Description : Fusionne les fichiers de matchs et de boxscores pour créer un dataset complet
# Auteur : Projet Lizard NBA 🦎
# ===============================================

import pandas as pd
import os
from glob import glob

def build_dataset(raw_folder="../data/raw", output_folder="../data/processed"):
    """Fusionne les fichiers de matchs et de boxscores dans un dataset unique"""
    
    # Charger tous les fichiers de matchs disponibles
    games_files = glob(os.path.join(raw_folder, "games_*.csv"))
    boxscore_files = glob(os.path.join(raw_folder, "boxscore_*.csv"))
    
    if not games_files:
        print("❌ Aucun fichier de matchs trouvé.")
        return
    
    if not boxscore_files:
        print("❌ Aucun fichier de boxscores trouvé.")
        return

    print(f"📂 {len(games_files)} fichiers de matchs trouvés")
    print(f"📂 {len(boxscore_files)} fichiers de boxscores trouvés")

    # Fusionner les fichiers de matchs
    games_list = [pd.read_csv(f) for f in games_files]
    games_df = pd.concat(games_list, ignore_index=True)

    # Fusionner les fichiers de boxscores
    box_list = [pd.read_csv(f) for f in boxscore_files]
    box_df = pd.concat(box_list, ignore_index=True)

    # Fusionner les deux tables sur la colonne GAME_ID
    merged_df = box_df.merge(games_df, on="GAME_ID", how="left")

    # Créer le dossier processed si nécessaire
    os.makedirs(output_folder, exist_ok=True)

    # Sauvegarder le dataset final
    output_path = os.path.join(output_folder, "nba_dataset.csv")
    merged_df.to_csv(output_path, index=False)

    print(f"\n✅ Dataset global créé : {output_path}")
    print(f"🧩 Lignes totales : {len(merged_df)}")
    print("🏁 Fusion terminée avec succès !")


if __name__ == "__main__":
    build_dataset()
