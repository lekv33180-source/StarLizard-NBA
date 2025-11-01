import pandas as pd
import os

def merge_datasets():
    print("🔗 Fusion des fichiers de matchs et de cotes...")

    games_path = "../data/raw/games_2025-10-31.csv"
    odds_path = "../data/raw/odds_current.csv"
    output_path = "../data/processed/merged_nba_data.csv"

    try:
        games_df = pd.read_csv(games_path)
        odds_df = pd.read_csv(odds_path)

        print(f"📄 {len(games_df)} matchs dans games.csv")
        print(f"💰 {len(odds_df)} lignes de cotes dans odds.csv")

        # Détection automatique de la colonne d'équipe à utiliser
        possible_cols = ["HOME_TEAM_NAME", "TEAM_NAME", "HOME_TEAM", "HOME_TEAM_ID", "TEAM_ABBREVIATION"]
        home_col = None

        for col in possible_cols:
            if col in games_df.columns:
                home_col = col
                break

        if not home_col:
            raise Exception("Aucune colonne reconnue pour le nom de l’équipe à domicile.")

        print(f"📌 Fusion sur la colonne trouvée : {home_col}")

        # Conversion en texte
        games_df[home_col] = games_df[home_col].astype(str)
        odds_df["home_team"] = odds_df["home_team"].astype(str)

        # Fusion
        merged_df = pd.merge(
            games_df,
            odds_df,
            how="left",
            left_on=home_col,
            right_on="home_team"
        )

        os.makedirs("../data/processed", exist_ok=True)
        merged_df.to_csv(output_path, index=False)

        print(f"✅ Fusion terminée ! Fichier enregistré dans : {output_path}")
        print(f"📈 Nombre total de lignes : {len(merged_df)}")

    except Exception as e:
        print("❌ Erreur pendant la fusion :", e)
        print("💡 Vérifie le nom exact des colonnes dans ton CSV avec :")
        print("   pd.read_csv('../data/raw/games_2025-10-31.csv').columns.tolist()")


# ✅ ICI on ajoute la bonne indentation (très important)
if __name__ == "__main__":
    merge_datasets()

