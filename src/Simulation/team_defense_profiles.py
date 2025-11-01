# -*- coding: utf-8 -*-
"""
team_defense_profiles.py
Version stable (NBA 2025-26)
→ Récupère les vraies stats défensives via LeagueGameFinder (Regular Season)
→ Calcule DEF_RATING, DEFENSE_INDEX et DEFENSE_TIER pour les 30 équipes NBA
"""

import pandas as pd
import numpy as np
from tqdm import tqdm
from pathlib import Path
from nba_api.stats.endpoints import leaguegamefinder
from nba_api.stats.static import teams as teams_static
import time

# === PARAMÈTRES ===
SEASON = "2025-26"
SEASON_TYPE = "Regular Season"

ROOT_SRC = Path(__file__).resolve().parents[1]
DATA_PROCESSED = ROOT_SRC.parent / "data" / "processed"
DATA_PROCESSED.mkdir(parents=True, exist_ok=True)
OUT_CSV = DATA_PROCESSED / "team_defense_profiles.csv"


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


# === FONCTION : calcul du DEFENSE_TIER ===
def defense_tier(series):
    q = series.quantile([0.2, 0.4, 0.6, 0.8]).values

    def tier(x):
        if x <= q[0]: return "Élite"
        if x <= q[1]: return "Solide"
        if x <= q[2]: return "Correcte"
        if x <= q[3]: return "Faible"
        return "Catastrophique"

    return series.apply(tier)


# === FONCTION PRINCIPALE ===
def build_defense_profiles():
    df = fetch_all_games()

    # Filtrer uniquement les matchs des équipes NBA actuelles
    nba_teams = pd.DataFrame(teams_static.get_teams())
    df = df[df["TEAM_ID"].isin(nba_teams["id"])]

    # Créer un miroir pour les stats adverses
    opp = df.copy()
    opp = opp.rename(columns={c: f"OPP_{c}" for c in [
        "TEAM_ID", "TEAM_ABBREVIATION", "TEAM_NAME",
        "PTS", "REB", "AST", "FG3M", "FGA", "FTA", "OREB", "TOV"
    ]})

    merged = df.merge(
        opp,
        on="GAME_ID",
        suffixes=("", "_OPP")
    )

    # Supprimer doublons et auto-jointures
    merged = merged[merged["TEAM_ID"] != merged["OPP_TEAM_ID"]]

    # Calculer moyennes concédées par équipe
    defense = merged.groupby(["TEAM_ID", "TEAM_NAME", "TEAM_ABBREVIATION"]).agg(
        GP=("GAME_ID", pd.Series.nunique),
        OPP_PTS=("OPP_PTS", "mean"),
        OPP_REB=("OPP_REB", "mean"),
        OPP_AST=("OPP_AST", "mean"),
        OPP_FG3M=("OPP_FG3M", "mean"),
        OPP_FGA=("OPP_FGA", "mean"),
        OPP_FTA=("OPP_FTA", "mean"),
        OPP_OREB=("OPP_OREB", "mean"),
        OPP_TOV=("OPP_TOV", "mean"),
    ).reset_index()

    # Calcul DEF_RATING & DEFENSE_INDEX
    defense["OPP_POSSESSIONS"] = defense.apply(
        lambda r: r["OPP_FGA"] + 0.44 * r["OPP_FTA"] - r["OPP_OREB"] + r["OPP_TOV"],
        axis=1
    )
    defense["DEF_RATING"] = 100 * (defense["OPP_PTS"] / defense["OPP_POSSESSIONS"])
    defense["DEFENSE_INDEX"] = 200 - defense["DEF_RATING"]
    defense["DEFENSE_TIER"] = defense_tier(defense["DEF_RATING"])

    # Nettoyage et arrondis
    for c in ["OPP_PTS", "OPP_REB", "OPP_AST", "OPP_FG3M", "DEF_RATING", "DEFENSE_INDEX"]:
        defense[c] = defense[c].round(2)

    defense = defense.sort_values("DEF_RATING").reset_index(drop=True)

    print(f"\n✅ {len(defense)} équipes traitées avec succès.")
    return defense


def main():
    print(f"🛡️ Génération complète des profils défensifs NBA {SEASON}...\n")
    df = build_defense_profiles()

    df.to_csv(OUT_CSV, index=False, encoding="utf-8")
    print(f"\n💾 Fichier sauvegardé : {OUT_CSV}")
    print("\nAperçu :")
    print(df.head(12).to_string(index=False))
    print("\n🎯 Profils défensifs NBA à jour et complets !")


if __name__ == "__main__":
    main()
