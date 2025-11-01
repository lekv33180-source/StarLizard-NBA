# -*- coding: utf-8 -*-
"""
analyze_valuebets_real.py
Compare projections équipes vs cotes H2H -> value_bets_real.csv
Value = proba_modèle / proba_cote (decimal)   (simple approx)
"""
import argparse, pandas as pd, numpy as np
from pathlib import Path

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--projections", required=True)  # projected_player_stats.csv (non utilisé ici) – utile à enrichir
    p.add_argument("--odds", required=True)
    p.add_argument("--games", required=True)
    p.add_argument("--out", required=True)
    p.add_argument("--min-value", type=float, default=1.5)
    a=p.parse_args()

    odds=pd.read_csv(a.odds)
    games=pd.read_csv(a.games)

    # Petite proba modèle : home favored si bookmaker home_odds < away_odds
    odds["p_home_book"]= 1.0/odds["home_odds"]
    odds["p_away_book"]= 1.0/odds["away_odds"]
    # normalisation
    s=odds["p_home_book"]+odds["p_away_book"]
    odds["p_home_book"]/=s; odds["p_away_book"]/=s

    # value brute (explo à affiner avec proj équipes)
    odds["value_home"]= (0.55) / odds["p_home_book"]
    odds["value_away"]= (0.45) / odds["p_away_book"]

    best=[]
    for _,r in odds.iterrows():
        if r["value_home"]>=a.min_value:
            best.append({"matchup":f"{r['home_team']} vs {r['away_team']}",
                         "side":"HOME","book":r["bookmaker"],"odds":r["home_odds"],
                         "value":r["value_home"]})
        if r["value_away"]>=a.min_value:
            best.append({"matchup":f"{r['home_team']} vs {r['away_team']}",
                         "side":"AWAY","book":r["bookmaker"],"odds":r["away_odds"],
                         "value":r["value_away"]})
    bets=pd.DataFrame(best)
    out=Path(a.out); out.parent.mkdir(parents=True, exist_ok=True)
    bets.to_csv(out, index=False)
    print(f"✅ Value bets -> {out} ({len(bets)} bets)")

if __name__=="__main__":
    main()
