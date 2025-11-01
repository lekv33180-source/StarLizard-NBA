import requests
import pandas as pd
from datetime import datetime, timedelta
import time

def get_headers():
    return {
        "Host": "stats.nba.com",
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)",
        "Accept": "application/json, text/plain, */*",
        "x-nba-stats-origin": "stats",
        "x-nba-stats-token": "true",
        "Referer": "https://www.nba.com/",
        "Connection": "keep-alive"
    }

def fetch_game_logs(days=10):
    end_date = datetime.today()
    start_date = end_date - timedelta(days=days)

    url = "https://stats.nba.com/stats/leaguegamelog"
    params = {
        "Counter": 1000,
        "Direction": "DESC",
        "LeagueID": "00",
        "PlayerOrTeam": "P",  # 'P' = Player stats ; 'T' = Team stats
        "Season": "2024-25",
        "SeasonType": "Regular Season",
        "Sorter": "DATE"
    }

    print("📊 Récupération des stats individuelles NBA...")
    player_data = requests.get(url, headers=get_headers(), params=params, timeout=10).json()

    params["PlayerOrTeam"] = "T"
    print("🏀 Récupération des stats collectives NBA...")
    team_data = requests.get(url, headers=get_headers(), params=params, timeout=10).json()

    return player_data, team_data


def parse_to_df(data):
    result_sets = data.get("resultSets", [])
    if not result_sets:
        return pd.DataFrame()
    
    headers = result_sets[0]["headers"]
    rows = result_sets[0]["rowSet"]
    return pd.DataFrame(rows, columns=headers)


def main():
    try:
        print("🚀 Lancement de la récupération des stats NBA (10 derniers jours)...")
        player_json, team_json = fetch_game_logs(10)

        player_df = parse_to_df(player_json)
        team_df = parse_to_df(team_json)

        if player_df.empty or team_df.empty:
            print("⚠️ Aucune donnée récupérée. Vérifie la connexion ou la saison.")
            return

        # Nettoyage rapide
        player_df.drop_duplicates(inplace=True)
        team_df.drop_duplicates(inplace=True)

        # Sauvegarde
        player_path = "../data/processed/player_stats.csv"
        team_path = "../data/processed/team_stats.csv"

        player_df.to_csv(player_path, index=False)
        team_df.to_csv(team_path, index=False)

        print(f"\n✅ Stats joueurs enregistrées : {len(player_df)} lignes dans {player_path}")
        print(f"✅ Stats équipes enregistrées : {len(team_df)} lignes dans {team_path}")

    except Exception as e:
        print(f"❌ Erreur pendant la récupération des stats : {e}")

if __name__ == "__main__":
    main()

