# ===============================================
# get_odds.py — ARJEL/ANJ only (EU region)
# ===============================================
import requests
import pandas as pd
import os

API_KEY = "a64c4a4f0190b618a30efc20f703555c"  # ta clé TheOddsAPI (test)
BOOKMAKERS_FR = ["betclic", "unibet", "parionssport"]  # ANJ/ARJEL
MARKETS = "h2h,spreads,totals"  # tu pourras ajouter player_points etc. plus tard

def get_arjel_odds():
    url = "https://api.the-odds-api.com/v4/sports/basketball_nba/odds/"
    params = {
        "apiKey": API_KEY,
        "regions": "eu",                       # Europe
        "markets": MARKETS,
        "bookmakers": ",".join(BOOKMAKERS_FR), # Filtre ANJ uniquement
        "oddsFormat": "decimal"
    }

    print(f"📡 Récupération des cotes (ARJEL only) — books: {BOOKMAKERS_FR}")
    r = requests.get(url, params=params)
    r.raise_for_status()
    data = r.json()

    rows = []
    for game in data:
        gid = game.get("id")
        home = game.get("home_team")
        away = game.get("away_team")
        for book in game.get("bookmakers", []):
            book_name = (book.get("title") or "").lower()
            # sécurité : si l’API renvoie un book hors liste, on saute
            if not any(b in book_name for b in BOOKMAKERS_FR):
                continue
            last_update = book.get("last_update")
            for market in book.get("markets", []):
                market_key = market.get("key")  # h2h / spreads / totals ...
                for outcome in market.get("outcomes", []):
                    rows.append({
                        "GAME_UUID": gid,
                        "home_team": home,
                        "away_team": away,
                        "bookmaker": book.get("title"),
                        "last_update": last_update,
                        "market": market_key,
                        "name": outcome.get("name"),      # Home / Away / Over / Under
                        "point": outcome.get("point"),    # line (ex: 226.5 ou spread)
                        "odds": outcome.get("price")      # cote décimale
                    })

    if not rows:
        print("⚠️ Aucune cote ARJEL reçue.")
        return None

    df = pd.DataFrame(rows)

    os.makedirs("../data/raw", exist_ok=True)
    out = "../data/raw/odds_arjel.csv"
    df.to_csv(out, index=False)
    print(f"💾 Cotes ARJEL enregistrées : {out} ({len(df)} lignes)")
    return df

if __name__ == "__main__":
    try:
        get_arjel_odds()
    except Exception as e:
        print("❌ Erreur cotes ARJEL :", e)

