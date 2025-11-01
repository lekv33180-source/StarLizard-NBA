import pandas as pd
import os

def load_data():
    print("📂 Chargement des datasets...")
    odds_path = "../data/raw/odds_arjel.csv"
    team_stats_path = "../data/processed/team_stats.csv"
    player_stats_path = "../data/processed/player_stats.csv"

    # Chargement des fichiers
    odds_df = pd.read_csv(odds_path)
    team_df = pd.read_csv(team_stats_path)
    player_df = pd.read_csv(player_stats_path)

    # Normalisation des noms d'équipes
    odds_df["home_team"] = odds_df["home_team"].str.strip().str.upper()
    odds_df["away_team"] = odds_df["away_team"].str.strip().str.upper()
    team_df["TEAM_NAME"] = team_df["TEAM_NAME"].str.strip().str.upper()
    player_df["TEAM_ABBREVIATION"] = player_df["TEAM_ABBREVIATION"].str.strip().str.upper()

    print("✅ Données chargées avec succès !")
    return odds_df, team_df, player_df


def merge_data(odds_df, team_df, player_df):
    print("🔗 Fusion des données...")

    # Moyenne des stats par équipe
    team_agg = team_df.groupby("TEAM_NAME").mean(numeric_only=True).reset_index()

    # Moyenne des stats par joueur (par équipe)
    player_agg = player_df.groupby("TEAM_ABBREVIATION").mean(numeric_only=True).reset_index()

    # Fusion team et player
    combined_stats = pd.merge(
        team_agg,
        player_agg,
        left_on="TEAM_NAME",
        right_on="TEAM_ABBREVIATION",
        how="left"
    )

    # Fusion finale avec les cotes
    merged_df = pd.merge(
        odds_df,
        combined_stats,
        left_on="home_team",
        right_on="TEAM_NAME",
        how="left",
        suffixes=("", "_home")
    )

    merged_df = pd.merge(
        merged_df,
        combined_stats,
        left_on="away_team",
        right_on="TEAM_NAME",
        how="left",
        suffixes=("_home", "_away")
    )

    print(f"✅ Fusion terminée : {len(merged_df)} lignes créées.")
    return merged_df


def save_merged_data(df):
    os.makedirs("../data/merged", exist_ok=True)
    output_path = "../data/merged/merged_dataset.csv"
    df.to_csv(output_path, index=False)
    print(f"💾 Données fusionnées enregistrées dans : {output_path}")


def main():
    odds_df, team_df, player_df = load_data()
    merged_df = merge_data(odds_df, team_df, player_df)
    save_merged_data(merged_df)


if __name__ == "__main__":
    main()
