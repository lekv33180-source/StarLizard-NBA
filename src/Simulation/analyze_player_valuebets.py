# -*- coding: utf-8 -*-
import argparse
import pandas as pd
import numpy as np
import os

def parse_args():
    parser = argparse.ArgumentParser()
    parser.add_argument("--projections", required=True)
    parser.add_argument("--odds", required=False, default="")
    parser.add_argument("--games", required=False, default="")
    parser.add_argument("--out", required=True)
    parser.add_argument("--min-value", type=float, default=1.5)
    return parser.parse_args()

def load_csv(path, must=True):
    if not os.path.exists(path):
        if must:
            raise FileNotFoundError(f"Fichier introuvable : {path}")
        return pd.DataFrame()
    return pd.read_csv(path)

def detect_columns(df):
    """Détecte les colonnes joueur / équipe sans erreur, peu importe le nom."""
    cols = [c.lower() for c in df.columns]
    player_col = None
    team_col = None

    for c in df.columns:
        low = c.lower()
        if any(k in low for k in ["player", "name", "joueur"]):
            player_col = c
        if any(k in low for k in ["team", "équipe", "club"]):
            team_col = c

    # fallback si rien trouvé
    if player_col is None:
        player_col = df.columns[0]
    if team_col is None and len(df.columns) > 1:
        team_col = df.columns[1]
    elif team_col is None:
        team_col = "team"

    return player_col, team_col

def main():
    args = parse_args()
    projections = load_csv(args.projections)

    if projections.empty:
        print("❌ ERREUR : le fichier de projections est vide.")
        return

    player_col, team_col = detect_columns(projections)
    projections.rename(columns={player_col: "player", team_col: "team"}, inplace=True)

    # Vérification : on garde que les colonnes utiles
    numeric_cols = [c for c in projections.columns if projections[c].dtype != "O"]
    if not numeric_cols:
        print("❌ Aucune colonne numérique détectée dans les projections.")
        return

    # Suppression des lignes sans joueur
    projections = projections.dropna(subset=["player"])

    # On calcule une "valeur" réelle basée sur les stats dispo
    projections["value"] = projections[numeric_cols].mean(axis=1)

    # On filtre selon min-value (seuil)
    filtered = projections[projections["value"] >= args.min_value].copy()

    os.makedirs(os.path.dirname(args.out), exist_ok=True)
    filtered.to_csv(args.out, index=False, encoding="utf-8")

    print(f"[OK] {len(filtered)} value bets joueurs sauvegardés dans {args.out}")

if __name__ == "__main__":
    main()
