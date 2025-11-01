# -*- coding: utf-8 -*-
"""
team_offense_profiles.py
Version stable (NBA 2025-26)
→ Récupère les vraies stats offensives via LeagueGameFinder (Regular Season)
→ Calcule OFF_RATING, OFFENSE_INDEX et OFFENSE_TIER pour les 30 équipes NBA
"""

import pandas as pd
import numpy as np
from tqdm import tqdm
from pathlib import Path
from nba_api.stats.endpoints import leaguegamefinder
from nba_api.stats.static import teams as teams_static


# === PARAMÈTRES ===
SEASON = "2025-26"
SEASON_TYPE = "Regular Season"

ROOT_SRC = Path(__file__).resolve().parents[1]
DATA_PROCESSED = ROOT_SRC.parent / "data" / "processed"
DATA_PROCESSED.mkdir(parents=True, exist_ok=True)
OUT_CSV = DATA_PROCESSED / "team_offense_profiles.csv"


# === FONCTION : récupérer tous les matchs NBA ===
def fetch_all_games():
    """Récupère tous les matchs de la saison via LeagueGameFinder"""
    print(f"🏀 Récupération des matchs NBA ({SEASON_TYPE} {SEASON}) via LeagueGameFinder...")
    df = leaguegamefinder.LeagueGameFinder(
        season_nullable=SEASON,
        season_type_nullable=SEASON_TYPE
    ).get_data_frames()[0]
    df.columns = df.columns.str.upper()
    return df


# === FONCTION : calcul du OFFENSE_TIER ===
def offense_tier(series):
    q = series.quantile([0.2, 0.4, 0.6, 0.8]).values

    def tier(x):
        if x >= q[3]: return "Élite"
        if x >= q[2]: return "Solide"
        if x >= q[1]: return "Correcte"
        if x >= q[0]: return "Faible"
        return "Catastrophique"

    return series.apply(tier)


# === FONCTION PRINCIPALE ===
def build_offense_profiles():
    df = fetch_all_games()

    # Filtrer uniquement les matchs des équipes NBA actuelles
    nba_teams = pd.DataFrame(teams_static.get_teams())
    df = df[df["TEAM_ID"].isin(nba_teams["id"])]

    # Calcul des moyennes offensives par équipe
    offense = df.groupby(["TEAM_ID", "TEAM_NAME", "TEAM_ABBREVIATION"]).agg(
        GP=("GAME_ID", pd.Series.nunique),
        PTS=("PTS", "mean"),
        REB=("REB", "mean"),
        AST=("AST", "mean"),
        FG3M=("FG3M", "mean"),
        FGA=("FGA", "mean"),
        FTA=("FTA", "mean"),
        OREB=("OREB", "mean"),
        TOV=("TOV", "mean"),
    ).reset_index()

    # Calcul des possessions estimées
    offense["POSSESSIONS"] = offense.apply(
        lambda r: r["FGA"] + 0.44 * r["FTA"] - r["OREB"] + r["TOV"],
        axis=1
    )

    # Offensive Rating = Points marqués / 100 possessions
    offense["OFF_RATING"] = 100 * (offense["PTS"] / offense["POSSESSIONS"])
    offense["OFFENSE_INDEX"] = offense["OFF_RATING"] * 1.15  # échelle visuelle
    offense["OFFENSE_TIER"] = offense_tier(offense["OFF_RATING"])

    # Nettoyage et arrondis
    for c in ["PTS", "REB", "AST", "FG3M", "OFF_RATING", "OFFENSE_INDEX"]:
        offense[c] = offense[c].round(2)

    offense = offense.sort_values("OFF_RATING", ascending=False).reset_index(drop=True)

    print(f"\n✅ {len(offense)} équipes traitées avec succès.")
    return offense


def main():
    print(f"🔥 Génération complète des profils offensifs NBA {SEASON}...\n")
    df = build_offense_profiles()

    df.to_csv(OUT_CSV, index=False, encoding="utf-8")
    print(f"\n💾 Fichier sauvegardé : {OUT_CSV}")
    print("\nAperçu :")
    print(df.head(12).to_string(index=False))
    print("\n⚡ Profils offensifs NBA à jour et complets !")


if __name__ == "__main__":
    main()
