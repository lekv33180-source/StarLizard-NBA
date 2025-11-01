# -*- coding: utf-8 -*-
"""
get_odds_real.py
Cotes réelles via TheOddsAPI (H2H). Échec si pas d'API key ou 0 match.
ENV: THEODDS_API_KEY
"""
import argparse, os, requests, pandas as pd
from pathlib import Path

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--date", required=True)
    p.add_argument("--games", required=True)
    p.add_argument("--out", required=True)
    a = p.parse_args()

    api_key = os.getenv("THEODDS_API_KEY", "").strip()
    if not api_key:
        raise SystemExit("THEODDS_API_KEY manquant (vraies cotes exigées).")

    # Lecture des matchs pour filtrer
    games = pd.read_csv(a.games)

    url = "https://api.the-odds-api.com/v4/sports/basketball_nba/odds"
    r = requests.get(url, params={
        "apiKey": api_key, "regions":"us", "markets":"h2h", "oddsFormat":"decimal"
    }, timeout=25)
    r.raise_for_status()
    data = r.json()

    rows=[]
    for game in data:
        comp = game.get("commence_time","")
        for book in game.get("bookmakers", []):
            mkts = book.get("markets", [])
            if not mkts: continue
            outcomes = mkts[0].get("outcomes", [])
            if len(outcomes)!=2: continue
            h, a_ = outcomes[0], outcomes[1]
            rows.append({
                "home_team": h["name"],
                "away_team": a_["name"],
                "home_odds": h["price"],
                "away_odds": a_["price"],
                "bookmaker": book["title"],
                "commence_time": comp
            })
    df = pd.DataFrame(rows)

    if df.empty:
        raise SystemExit("Aucune cote récupérée (TheOddsAPI).")

    # normalisation noms pour jointure souple
    def norm(x): return str(x).strip().lower().replace(" ","").replace(".","")
    games["_h"] = games["home_team"].map(norm); games["_a"] = games["away_team"].map(norm)
    df["_h"] = df["home_team"].map(norm); df["_a"] = df["away_team"].map(norm)

    m = df.merge(games[["_h","_a","home_team","away_team"]], on=["_h","_a"], how="inner")
    if m.empty:
        raise SystemExit("Les cotes ne correspondent à aucun match du jour (check mapping équipes).")

    out = Path(a.out); out.parent.mkdir(parents=True, exist_ok=True)
    m.drop(columns=["_h","_a"]).to_csv(out, index=False)
    print(f"✅ {len(m)} lignes cotes sauvegardées -> {out}")

if __name__=="__main__":
    main()
