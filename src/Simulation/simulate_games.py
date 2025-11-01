# Simulation/simulate_games.py
# -*- coding: utf-8 -*-
"""
Simulateur Monte Carlo NBA (réaliste 2025-26)
Adapté pour structure :
Projet Lizard NBA/
 ├── data/
 │    ├── raw/
 │    └── processed/
 └── src/
      └── Simulation/
"""

import os
import glob
import numpy as np
import pandas as pd
from datetime import datetime
from tqdm import tqdm

np.random.seed(42)

# === CHEMINS AUTOMATIQUES ADAPTÉS ===
ROOT = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.normpath(os.path.join(ROOT, "..", ".."))
DATA = os.path.join(PROJECT_ROOT, "data")
RAW = os.path.join(DATA, "raw")
PROC = os.path.join(DATA, "processed")

PLAYER_PROFILES = os.path.join(PROC, "player_profiles.csv")
TEAM_STATS = os.path.join(PROC, "team_stats.csv")
PREDICTIONS_OUT = os.path.join(PROC, "predictions.csv")
SIMULATIONS_OUT = os.path.join(PROC, "game_simulations.csv")


# -------------------- UTILS --------------------
def latest_games_csv():
    files = sorted(glob.glob(os.path.join(RAW, "games_*.csv")))
    if not files:
        raise FileNotFoundError("Aucun fichier de matchs trouvé dans data/raw (games_YYYY-MM-DD.csv).")
    return files[-1]


def safe_col(df, name, default):
    if name not in df.columns:
        df[name] = default
    return df[name]


def clip_nonneg(x):
    return np.maximum(0.0, x)


def gaussian_sample(mean, std, size=None):
    std = np.maximum(std, 1e-6)
    return np.random.normal(loc=mean, scale=std, size=size)


# -------------------- CHARGEMENT --------------------
def load_player_profiles(path=PLAYER_PROFILES):
    if not os.path.exists(path):
        raise FileNotFoundError(f"Fichier introuvable : {path}")
    df = pd.read_csv(path)
    expected = [
        "PLAYER_ID", "TEAM_ID", "MIN_mean", "MIN_std",
        "PTS_mean", "PTS_std", "REB_mean", "REB_std",
        "AST_mean", "AST_std", "FG3M_mean", "FG3M_std"
    ]
    for c in expected:
        if c not in df.columns:
            df[c] = 0.0
    if "ACTIVE" not in df.columns:
        df["ACTIVE"] = True
    return df


def load_team_stats(path=TEAM_STATS):
    if not os.path.exists(path):
        return pd.DataFrame(columns=["TEAM_ID", "PLUS_MINUS"])
    df = pd.read_csv(path)
    if "TEAM_ID" not in df.columns:
        possible = [c for c in df.columns if "TEAM_ID" in c]
        if possible:
            df = df.rename(columns={possible[0]: "TEAM_ID"})
    return df


def load_games(path=None):
    path = path or latest_games_csv()
    df = pd.read_csv(path)
    rename_map = {}
    if "HOME_TEAM_ID" not in df.columns:
        for c in df.columns:
            if "HOME" in c and "TEAM" in c:
                rename_map[c] = "HOME_TEAM_ID"
    if "VISITOR_TEAM_ID" not in df.columns:
        for c in df.columns:
            if ("VISITOR" in c or "AWAY" in c) and "TEAM" in c:
                rename_map[c] = "VISITOR_TEAM_ID"
    df = df.rename(columns=rename_map)
    if not {"HOME_TEAM_ID", "VISITOR_TEAM_ID"}.issubset(df.columns):
        raise ValueError("Colonnes manquantes dans le fichier de matchs.")
    return df[["HOME_TEAM_ID", "VISITOR_TEAM_ID"]].dropna().astype(int)


# -------------------- DEFENSE --------------------
def build_defense_factor(team_stats):
    if team_stats.empty or "PLUS_MINUS" not in team_stats.columns:
        return lambda team_id: 1.0
    pm = team_stats.groupby("TEAM_ID")["PLUS_MINUS"].mean()
    rank = pm.rank(pct=True)
    def_mod = rank.to_dict()

    def get_factor(team_id):
        r = def_mod.get(int(team_id), 0.5)
        if r >= 0.8: return 0.90
        if r >= 0.6: return 0.95
        if r >= 0.4: return 1.00
        if r >= 0.2: return 1.05
        return 1.10
    return get_factor


# -------------------- ROTATIONS --------------------
def build_rotation(players, team_id, n=9):
    pool = players[(players["TEAM_ID"] == int(team_id)) & (players["ACTIVE"] == True)].copy()
    if pool.empty:
        return players.sample(min(n, len(players))).copy()
    safe_col(pool, "MIN_mean", 24.0)
    safe_col(pool, "MIN_std", 6.0)
    rot = pool.sort_values("MIN_mean", ascending=False).head(n).copy()
    for col in ["PTS_std", "REB_std", "AST_std", "FG3M_std", "MIN_std"]:
        safe_col(rot, col, 1.5)
        rot[col] = rot[col].clip(lower=0.5, upper=8.0)
    return rot


# -------------------- SIMULATION --------------------
def simulate_match(home_rot, away_rot, def_fac_home, def_fac_away, n_iter=500):
    home_scores, away_scores = [], []
    for _ in range(n_iter):
        h_min = gaussian_sample(home_rot["MIN_mean"].values, home_rot["MIN_std"].values)
        a_min = gaussian_sample(away_rot["MIN_mean"].values, away_rot["MIN_std"].values)
        h_min, a_min = clip_nonneg(h_min), clip_nonneg(a_min)
        h_scale = np.clip(h_min / np.maximum(home_rot["MIN_mean"].values, 1e-6), 0.3, 1.7)
        a_scale = np.clip(a_min / np.maximum(away_rot["MIN_mean"].values, 1e-6), 0.3, 1.7)

        h_pts = gaussian_sample(home_rot["PTS_mean"].values * def_fac_away, home_rot["PTS_std"].values) * h_scale
        a_pts = gaussian_sample(away_rot["PTS_mean"].values * def_fac_home, away_rot["PTS_std"].values) * a_scale
        h_pts += np.random.normal(0, 2.0)
        a_pts += np.random.normal(0, 2.0)

        home_scores.append(np.sum(clip_nonneg(h_pts)))
        away_scores.append(np.sum(clip_nonneg(a_pts)))

    home_scores, away_scores = np.array(home_scores), np.array(away_scores)
    prob_home = float(np.mean(home_scores > away_scores))
    prob_away = 1.0 - prob_home
    return float(np.mean(home_scores)), float(np.mean(away_scores)), prob_home, prob_away


# -------------------- MAIN --------------------
def main():
    os.makedirs(PROC, exist_ok=True)
    print("🏀 Chargement des profils joueurs...")
    players = load_player_profiles(PLAYER_PROFILES)
    print("📊 Chargement des stats équipes...")
    tstats = load_team_stats(TEAM_STATS)
    get_def_factor = build_defense_factor(tstats)
    games_path = latest_games_csv()
    print(f"📅 Chargement des matchs : {os.path.basename(games_path)}")
    games = load_games(games_path)

    rows, sim_rows = [], []
    print("🧪 Simulation des matchs en cours...")
    for idx in tqdm(range(len(games))):
        home_id, away_id = int(games.iloc[idx]["HOME_TEAM_ID"]), int(games.iloc[idx]["VISITOR_TEAM_ID"])
        home_rot, away_rot = build_rotation(players, home_id), build_rotation(players, away_id)
        home_def, away_def = get_def_factor(home_id), get_def_factor(away_id)
        h_mean, a_mean, p_home, p_away = simulate_match(home_rot, away_rot, home_def, away_def, n_iter=500)

        rows.append({
            "game_uuid": f"{home_id}-{away_id}-{datetime.utcnow().strftime('%Y%m%d%H%M%S')}",
            "home_team_id": home_id,
            "away_team_id": away_id,
            "pred_home_mean": round(h_mean, 2),
            "pred_away_mean": round(a_mean, 2),
            "home_win_prob": round(p_home, 3),
            "away_win_prob": round(p_away, 3)
        })

    preds = pd.DataFrame(rows)
    preds.to_csv(PREDICTIONS_OUT, index=False)
    print(f"✅ Prédictions enregistrées dans {PREDICTIONS_OUT}")
    print(preds.head(8).to_string(index=False))


if __name__ == "__main__":
    main()

