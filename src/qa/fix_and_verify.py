# -*- coding: utf-8 -*-
"""
fix_and_verify.py
Vérifie alignements clés : games_today.csv vs odds_today.csv vs projections joueurs
Sortie : qa_report_today.csv
"""
import argparse, pandas as pd
from pathlib import Path

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--projections", required=True)
    p.add_argument("--odds", required=True)
    p.add_argument("--games", required=True)
    p.add_argument("--out", required=True)
    a=p.parse_args()

    g=pd.read_csv(a.games)
    o=pd.read_csv(a.odds)
    pj=pd.read_csv(a.projections)

    def norm(x): return str(x).strip().lower().replace(" ","").replace(".","")
    g["_h"]=g["home_team"].map(norm); g["_a"]=g["away_team"].map(norm)
    o["_h"]=o["home_team"].map(norm); o["_a"]=o["away_team"].map(norm)

    # jointure
    mo=g.merge(o[["_h","_a","bookmaker"]], on=["_h","_a"], how="left")
    mis=mo[mo["bookmaker"].isna()][["home_team","away_team"]]
    report = pd.DataFrame({
        "matches_total":[len(g)],
        "odds_total":[len(o)],
        "proj_players_total":[len(pj)],
        "mismatches_games_vs_odds":[len(mis)]
    })
    out=Path(a.out); out.parent.mkdir(parents=True, exist_ok=True)
    report.to_csv(out, index=False)
    print(f"✅ QA -> {out}")
    if len(mis)>0:
        print("⚠️ Mismatches:", len(mis))

if __name__=="__main__":
    main()
