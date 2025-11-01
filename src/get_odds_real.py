# get_odds_real.py — version filtrée FR (ARJEL)
import requests
import pandas as pd

API_KEY = "a64c4a4f0190b618a30efc20f703555c"  # ta clé

# Bookmakers légaux en France
AUTHORIZED_BOOKMAKERS = [
    "Betclic (FR)",
    "ParionsSport (FR)",
    "Winamax (FR)",
    "Zebet (FR)",
    "PMU (FR)",
    "Unibet (FR)"
]

def get_odds():
    url = f"https://api.the-odds-api.com/v4/sports/basketball_nba/odds/?apiKey={API_KEY}&regions=eu&markets=h2h&oddsFormat=decimal"
    resp = requests.get(url)
    data = resp.json()

    if not isinstance(data, list):
        print("⚠️ Erreur API :", data)
        return

    odds_list = []
    for entry in data:
        try:
            home_team = entry.get("home_team")
            away_team = entry.get("away_team")

            bookmakers = entry.get("bookmakers", [])
            for bookmaker in bookmakers:
                if bookmaker["title"] not in AUTHORIZED_BOOKMAKERS:
                    continue  # on skip les bookies non FR

                markets = bookmaker.get("markets", [])
                if not markets:
                    continue

                outcomes = markets[0].get("outcomes", [])
                home_odd = next((o["price"] for o in outcomes if o["name"] == home_team), None)
                away_odd = next((o["price"] for o in outcomes if o["name"] == away_team), None)

                odds_list.append({
                    "home_team": home_team,
                    "away_team": away_team,
                    "odds_home": home_odd,
                    "odds_away": away_odd,
                    "bookmaker": bookmaker["title"]
                })
        except Exception as e:
            print(f"Erreur sur un match : {e}")

    df = pd.DataFrame(odds_list)

    # Si aucun bookmaker FR trouvé → on le précise
    if df.empty:
        print("⚠️ Aucune cote trouvée chez les bookmakers FR autorisés.")
    else:
        out_path = "../data/raw/odds_today.csv"
        df.to_csv(out_path, index=False)
        print(f"✅ {len(df)} cotes FR enregistrées dans {out_path}")
        print(df.head())

    return df

if __name__ == "__main__":
    get_odds()
