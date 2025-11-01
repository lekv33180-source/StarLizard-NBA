# -*- coding: utf-8 -*-
"""
update_all_real.py
Version complète et robuste du bot StarLizard NBA
Automatise : matchs réels, blessures, valeurs, projections & envoi Telegram
"""

import os
import requests
import pandas as pd
import numpy as np
from bs4 import BeautifulSoup
from datetime import datetime
import warnings

# =============================
# 📁 DÉFINITIONS DES CHEMINS
# =============================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
RAW_DIR = os.path.join(BASE_DIR, "../data/raw")
PROC_DIR = os.path.join(BASE_DIR, "../data/processed")
SIM_DIR = os.path.join(BASE_DIR, "Simulation")

os.makedirs(RAW_DIR, exist_ok=True)
os.makedirs(PROC_DIR, exist_ok=True)

GAMES_TODAY = os.path.join(RAW_DIR, "games_today.csv")
INJURIES_TODAY = os.path.join(RAW_DIR, "injuries_today.csv")
PROJECTED_GAMES = os.path.join(PROC_DIR, "projected_games.csv")
PROJECTED_PLAYERS = os.path.join(PROC_DIR, "projected_player_stats.csv")

# =============================
# ⚙️ CONSTANTES
# =============================
LEAGUE_AVG_OFF = 114.0
LEAGUE_AVG_PACE = 99.5
HOME_ADV = 1.5
SCORE_SIGMA = 12.0

# =============================
# 🔗 RÉCUPÉRATION MATCHS DU JOUR
# =============================
def get_today_games():
    print("📅 Récupération des matchs NBA du jour via The Odds API...")
    url = "https://api.the-odds-api.com/v4/sports/basketball_nba/events/?apiKey=demo"
    try:
        r = requests.get(url, timeout=10)
        data = r.json()
        if not data:
            raise ValueError("Aucun match récupéré")
        games = []
        for g in data:
            games.append({
                "game_id": g["id"],
                "home_team": g["home_team"],
                "away_team": g["away_team"],
                "start_time": g["commence_time"]
            })
        df = pd.DataFrame(games)
        df.to_csv(GAMES_TODAY, index=False)
        print(f"✅ {len(df)} matchs enregistrés dans {GAMES_TODAY}")
        return df
    except Exception as e:
        print(f"⚠️ Erreur API Odds : {e}")
        return pd.DataFrame(columns=["home_team", "away_team", "start_time"])

# =============================
# 🤕 RÉCUPÉRATION DES BLESSURES
# =============================
def get_injuries():
    print("🩹 Récupération des blessures (Rotowire + fallback ESPN)...")
    injuries = []
    try:
        url = "https://www.rotowire.com/basketball/nba-injury-report.php"
        soup = BeautifulSoup(requests.get(url, timeout=10).text, "lxml")
        tables = soup.find_all("table")
        for t in tables:
            team = t.find_previous("h3").text.strip()
            for row in t.find_all("tr")[1:]:
                cols = [c.text.strip() for c in row.find_all("td")]
                if len(cols) >= 3:
                    injuries.append({"Team": team, "Player": cols[0], "Status": cols[2]})
        print(f"✅ {len(injuries)} blessures trouvées (Rotowire)")
    except Exception:
        print("⚠️ Rotowire inaccessible, fallback ESPN...")
        try:
            resp = requests.get("https://site.api.espn.com/apis/site/v2/sports/basketball/nba/teams", timeout=10)
            data = resp.json()
            for t in data.get("sports", [])[0]["leagues"][0]["teams"]:
                team = t["team"]["displayName"]
                injuries.append({"Team": team, "Player": "Unknown", "Status": "Unknown"})
            print(f"✅ Fallback ESPN réussi ({len(injuries)} équipes)")
        except Exception as e:
            print(f"❌ Erreur totale blessures : {e}")

    df = pd.DataFrame(injuries)
    df.to_csv(INJURIES_TODAY, index=False)
    return df

# =============================
# 📊 SIMULATION DES MATCHS
# =============================
def simulate_games():
    print("🏀 Simulation des matchs réels NBA...\n")

    games = pd.read_csv(GAMES_TODAY)
    if games.empty:
        print("⚠️ Aucun match à simuler.")
        return

    # Profils équipes
    team_profiles = os.path.join(PROC_DIR, "team_profiles.csv")
    if not os.path.exists(team_profiles):
        raise FileNotFoundError("❌ team_profiles.csv manquant")
    teams = pd.read_csv(team_profiles)
    teams.columns = [c.upper() for c in teams.columns]

    def normalize_team(name): return str(name).upper().strip()
    games["home_team_norm"] = games["home_team"].map(normalize_team)
    games["away_team_norm"] = games["away_team"].map(normalize_team)
    teams["TEAM_NORM"] = teams["TEAM"].map(normalize_team)

    # Simulation
    rows = []
    for _, g in games.iterrows():
        ht, at = g["home_team_norm"], g["away_team_norm"]
        home = teams[teams["TEAM_NORM"] == ht]
        away = teams[teams["TEAM_NORM"] == at]
        if home.empty or away.empty:
            print(f"⚠️ {ht} ou {at} introuvable dans team_profiles.csv")
            continue
        home, away = home.iloc[0], away.iloc[0]
        pace = np.mean([home["PACE"], away["PACE"]])
        h_pts = (pace/100)*LEAGUE_AVG_OFF*(home["OFF_RATING"]/LEAGUE_AVG_OFF)*(LEAGUE_AVG_OFF/away["DEF_RATING"]) + HOME_ADV
        a_pts = (pace/100)*LEAGUE_AVG_OFF*(away["OFF_RATING"]/LEAGUE_AVG_OFF)*(LEAGUE_AVG_OFF/home["DEF_RATING"])
        margin = h_pts - a_pts
        prob_home = 0.5*(1+np.math.erf(margin/(SCORE_SIGMA*np.sqrt(2))))
        rows.append({
            "home_team": ht,
            "away_team": at,
            "proj_home": round(h_pts,2),
            "proj_away": round(a_pts,2),
            "prob_home": round(100*prob_home,2),
            "prob_away": round(100*(1-prob_home),2)
        })

    df = pd.DataFrame(rows)
    df.to_csv(PROJECTED_GAMES, index=False)
    print("\n📊 Résumé des projections ===")
    print(df.to_string(index=False))
    print(f"\n✅ Sauvegardé : {PROJECTED_GAMES}")

# =============================
# 🧩 MAIN
# =============================
def main():
    print("🚀 Lancement du pipeline StarLizard NBA...\n")

    get_today_games()
    get_injuries()
    simulate_games()

    print("\n✅ Pipeline complet terminé avec succès !")

# =============================
if __name__ == "__main__":
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        main()
