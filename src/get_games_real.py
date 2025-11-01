# get_games_real.py
import requests
import pandas as pd
from datetime import datetime

def get_nba_games():
    today = datetime.now().strftime("%Y%m%d")
    url = f"https://site.api.espn.com/apis/site/v2/sports/basketball/nba/scoreboard?dates={today}"
    resp = requests.get(url)
    data = resp.json()

    games = []
    for event in data.get("events", []):
        home = event["competitions"][0]["competitors"][0]["team"]["displayName"]
        away = event["competitions"][0]["competitors"][1]["team"]["displayName"]
        game_id = event["id"]
        start_time = event["competitions"][0]["date"]
        games.append({
            "game_id": game_id,
            "home_team": home,
            "away_team": away,
            "start_time": start_time
        })

    df = pd.DataFrame(games)
    out_path = "../data/raw/games_today.csv"
    df.to_csv(out_path, index=False)
    print(f"✅ {len(df)} matchs NBA du jour enregistrés dans {out_path}")
    print(df)
    return df

if __name__ == "__main__":
    get_nba_games()
