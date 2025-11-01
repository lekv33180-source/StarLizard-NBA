import pandas as pd
import numpy as np
import os

def compute_value_bets():
    print("🧮 Calcul des value bets en cours...")

    # 📂 Fichiers utilisés
    merged_path = "../data/merged/merged_dataset.csv"
    odds_path = "../data/raw/odds_arjel.csv"
    output_path = "../data/processed/value_bets.csv"

    try:
        # Chargement des fichiers
        merged_df = pd.read_csv(merged_path)
        odds_df = pd.read_csv(odds_path)

        print(f"✅ {len(merged_df)} lignes de données fusionnées chargées")
        print(f"✅ {len(odds_df)} lignes de cotes chargées")

        # Nettoyage rapide
        odds_df = odds_df.dropna(subset=["home_team", "away_team", "odds"])
        odds_df["odds"] = odds_df["odds"].astype(float)

        # 🎯 Simulation provisoire des probabilités (en attendant le vrai modèle)
        np.random.seed(42)
        odds_df["predicted_home_win_prob"] = np.random.uniform(0.35, 0.65, len(odds_df))

        # 💰 Calcul de la value
        odds_df["implied_prob"] = 1 / odds_df["odds"]
        odds_df["value"] = odds_df["predicted_home_win_prob"] - odds_df["implied_prob"]

        # 🎯 Seuil de 16 %
        value_threshold = 0.16
        strong_values = odds_df[odds_df["value"] > value_threshold].copy()

        if strong_values.empty:
            print(f"⚠️ Aucune value supérieure à {value_threshold*100:.0f}% trouvée.")
        else:
            print(f"🏆 {len(strong_values)} value bets trouvés au-dessus de {value_threshold*100:.0f}% !")
            print(strong_values[["home_team", "away_team", "bookmaker", "odds", "value"]])

        # Sauvegarde
        os.makedirs("../data/processed", exist_ok=True)
        strong_values.to_csv(output_path, index=False)
        print(f"💾 Fichier enregistré : {output_path}")

    except Exception as e:
        print("❌ Erreur pendant le calcul des values :", e)


if __name__ == "__main__":
    compute_value_bets()
