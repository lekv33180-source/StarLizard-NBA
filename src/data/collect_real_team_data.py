# -*- coding: utf-8 -*-
"""
collect_real_team_data.py
Récupère les stats avancées d’équipes réelles NBA (saison 2025-26) depuis stats.nba.com
"""
import argparse
import requests
import pandas as pd
import time
from requests.adapters import HTTPAdapter, Retry
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "data" / "raw"
RAW.mkdir(parents=True, exist_ok=True)

NBA_HEADERS = {
    "Host": "stats.nba.com",
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)",
    "Accept": "application/json, text/plain, */*",
    "Referer": "https://www.nba.com/",
    "x-nba-stats-token": "true",
    "Origin": "https://www.nba.com",
}

ENDPOINT = "https://stats.nba.com/stats/leaguedashteamstats"

def requests_session():
    s = requests.Session()
    retries = Retry(total=3, backoff_factor=0.8, status_forcelist=[429, 500, 502, 503, 504])
    s.mount("https://", HTTPAdapter(max_retries=retries))
    return s

def fetch_team_ratings(season="2025-26", season_type="Regular Season"):
    params = {
        "MeasureType": "Advanced",
        "PerMode": "PerGame",
        "Season": season,
        "SeasonType": season_type,
        "PaceAdjust": "N",
        "PlusMinus": "N",
        "Rank": "N",
    }
    s = requests_session()
    r = s.get(ENDPOINT, headers=NBA_HEADERS, params=params, timeout=20)
    r.raise_for_status()
    data = r.json()["resultSets"][0]
    df = pd.DataFrame(data["rowSet"], columns=data["headers"])
    cols = ["TEAM_ID", "TEAM_NAME", "GP", "W", "L", "OFF_RATING", "DEF_RATING", "NET_RATING", "PACE"]
    df = df[cols]
    df.to_csv(RAW / "team_ratings.csv", index=False)
    print(f"✅ team_ratings.csv sauvegardé ({len(df)} équipes)")
    return df

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--season", default="2025-26")
    args = parser.parse_args()
    fetch_team_ratings(args.season)
