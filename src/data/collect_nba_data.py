# -*- coding: utf-8 -*-
"""
collect_real_team_data.py
Récupération des stats d'équipes réelles (saison 2025-26 par défaut) depuis stats.nba.com
Sortie: data/raw/team_ratings.csv (réel, pas de placeholder)
"""
import argparse
import time
from pathlib import Path
import requests
import pandas as pd
from requests.adapters import HTTPAdapter, Retry

# ---------- Chemins ----------
ROOT = Path(__file__).resolve().parents[2]  # .../Projet Lizard NBA
RAW = ROOT / "data" / "raw"
RAW.mkdir(parents=True, exist_ok=True)

# ---------- Headers NBA (anti 403) ----------
NBA_HEADERS = {
    "Host": "stats.nba.com",
    "Connection": "keep-alive",
    "Pragma": "no-cache",
    "Cache-Control": "no-cache",
    "sec-ch-ua": '"Chromium";v="128", "Not A(Brand";v="99", "Google Chrome";v="128"',
    "Accept": "application/json, text/plain, */*",
    "Referer": "https://www.nba.com/",
    "x-nba-stats-origin": "stats",
    "x-nba-stats-token": "true",
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0 Safari/537.36",
    "sec-ch-ua-platform": "Windows",
    "Origin": "https://www.nba.com",
    "Accept-Language": "en-US,en;q=0.9,fr;q=0.8",
}

ENDPOINT = "https://stats.nba.com/stats/leaguedashteamstats"

def session_with_retries(total=4, backoff=0.6):
    s = requests.Session()
    retries = Retry(
        total=total,
        read=total,
        connect=total,
        backoff_factor=backoff,
        status_forcelist=(429, 500, 502, 503, 504),
        allowed_methods=frozenset(["GET"])
    )
    s.mount("https://", HTTPAdapter(max_retries=retries))
    return s

def fetch_team_advanced(season: str, season_type: str = "Regular Season") -> pd.DataFrame:
    params = {
        "MeasureType": "Advanced",
        "PerMode": "PerGame",
        "PaceAdjust": "N",
        "Season": season,
        "SeasonType": season_type,
        "PlusMinus": "N",
        "Rank": "N",
        "Conference": "",
        "Division": "",
        "Outcome": "",
        "Location": "",
        "Month": 0,
        "SeasonSegment": "",
        "DateFrom": "",
        "DateTo": "",
        "OpponentTeamID": 0,
        "VsConference": "",
        "VsDivision": "",
        "GameSegment": "",
        "Period": 0,
        "LastNGames": 0,
        "TwoWay": 0
    }

    sess = session_with_retries()
    r = sess.get(ENDPOINT, headers=NBA_HEADERS, params=params, timeout=25)
    r.raise_for_status()
    j = r.json()
    rs = j["resultSets"][0]
    cols = rs["headers"]
    rows = rs["rowSet"]
    df = pd.DataFrame(rows, columns=cols)

    # Colonnes clés
    keep = [
        "TEAM_ID","TEAM_NAME","GP","W","L",
        "OFF_RATING","DEF_RATING","NET_RATING","PACE",
        "AST_RATIO","OREB_PCT","DREB_PCT","TS_PCT","EFG_PCT","TOV_PCT","FTA_RATE"
    ]
    df = df[keep].copy()
    # Types
    for c in ["GP","W","L"]:
        df[c] = pd.to_numeric(df[c], errors="coerce").fillna(0).astype(int)
    num_cols = [c for c in df.columns if c not in ["TEAM_ID","TEAM_NAME","GP","W","L"]]
    for c in num_cols:
        df[c] = pd.to_numeric(df[c], errors="coerce")

    return df

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--season", default="2025-26", help="Saison NBA (ex: 2025-26)")
    ap.add_argument("--season-type", default="Regular Season")
    ap.add_argument("--out", default=str(RAW / "team_ratings.csv"))
    args = ap.parse_args()

    print(f"⛏️  Collecte team advanced {args.season} ({args.season_type}) ...")
    tries = 0
    while True:
        tries += 1
        try:
            df = fetch_team_advanced(args.season, args.season_type)
            break
        except Exception as e:
            if tries >= 3:
                raise
            print(f"[WARN] tentative {tries} ratée: {e} -> retry...")
            time.sleep(1.2)

    # A moyennes de ligue (utiles aux projections)
    league_avgs = df[["OFF_RATING","DEF_RATING","PACE"]].mean().to_dict()
    df.attrs["league_avgs"] = league_avgs  # méta

    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(out_path, index=False)
    print(f"✅ team_ratings.csv sauvegardé -> {out_path}")
    print(f"   Moyennes ligue: {league_avgs}")

if __name__ == "__main__":
    main()
