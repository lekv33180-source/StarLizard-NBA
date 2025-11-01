# -*- coding: utf-8 -*-
"""
compute_values_real.py — value bets équipes (réel) en fusionnant cotes & nos proba.
Entrées attendues:
  data/raw/games_today.csv
  data/raw/odds_today.csv     (home_odds, away_odds OU home_decimal, away_decimal)
  data/processed/projected_team_stats.csv (home_score, away_score)
  data/raw/injuries_today.csv (facultatif)
Sortie:
  data/processed/value_bets_real.csv
"""
import argparse, os, pandas as pd, numpy as np, datetime as dt

RAW="data/raw"; PRO="data/processed"; OUT=os.path.join(PRO,"value_bets_real.csv")

def read_csv(path):
    if not os.path.exists(path): return pd.DataFrame()
    try: return pd.read_csv(path)
    except: return pd.read_csv(path, encoding="utf-8", engine="python")

def first_col(df, candidates):
    for c in candidates:
        if c in df.columns: return c
    # try case-insensitive
    up = {c.upper():c for c in df.columns}
    for c in candidates:
        if c.upper() in up: return up[c.upper()]
    raise KeyError(f"Aucune colonne trouvée parmi {candidates} dans {df.columns.tolist()}")

def to_probs_from_scores(home, away):
    # Elo-lite: convertir différences de scores attendus en probas
    diff = home - away
    p_home = 1/(1+np.exp(-diff/5.0))
    return float(p_home), 1-float(p_home)

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--date", default=dt.datetime.utcnow().date().isoformat())
    ap.add_argument("--season", default="2025-26")
    ap.add_argument("--out", default=OUT)
    args=ap.parse_args()

    games = read_csv(os.path.join(RAW,"games_today.csv"))
    odds  = read_csv(os.path.join(RAW,"odds_today.csv"))
    teams = read_csv(os.path.join(PRO,"projected_team_stats.csv"))
    inj   = read_csv(os.path.join(RAW,"injuries_today.csv"))  # facultatif

    if games.empty or teams.empty:
        pd.DataFrame(columns=["matchup","odds_home","odds_away","prob_home","prob_away","value_home","value_away","reco"]).to_csv(args.out, index=False); print("[WARN] entrées vides"); return

    # Harmoniser noms équipes dans odds
    if not odds.empty:
        ht = first_col(odds, ["home_team","HOME","Home","home"])
        at = first_col(odds, ["away_team","AWAY","Away","away"])
        oh = first_col(odds, ["odds_home","home_decimal","HOME_ODDS"])
        oa = first_col(odds, ["odds_away","away_decimal","AWAY_ODDS"])
        odds = odds.rename(columns={ht:"home_team", at:"away_team", oh:"odds_home", oa:"odds_away"})
    else:
        # fabriquer cotes neutres à 1.90 / 1.90
        odds = games[["home_team","away_team"]].copy()
        odds["odds_home"]=1.90; odds["odds_away"]=1.90

    # Join sur équipes
    df = games.merge(teams, on=["game_id","home_team","away_team"], how="left").merge(
        odds, on=["home_team","away_team"], how="left"
    )

    df["odds_home"]=pd.to_numeric(df["odds_home"], errors="coerce").fillna(1.90)
    df["odds_away"]=pd.to_numeric(df["odds_away"], errors="coerce").fillna(1.90)
    df["prob_home"], df["prob_away"] = zip(*df.apply(lambda r: to_probs_from_scores(r["home_score"], r["away_score"]),axis=1))

    # Expected value (valeur = prob*odds - 1)
    df["value_home"] = df["prob_home"]*df["odds_home"] - 1
    df["value_away"] = df["prob_away"]*df["odds_away"] - 1
    df["matchup"] = df["away_team"] + " @ " + df["home_team"]
    df["reco"] = np.where(df["value_home"]>df["value_away"],
                          np.where(df["value_home"]>0,"BET HOME","PASS"),
                          np.where(df["value_away"]>0,"BET AWAY","PASS"))

    out = df[["matchup","odds_home","odds_away","prob_home","prob_away","value_home","value_away","reco"]].copy()
    os.makedirs(PRO, exist_ok=True)
    out.to_csv(args.out, index=False)
    print(f"[OK] Value bets équipes -> {os.path.abspath(args.out)}")

if __name__=="__main__":
    main()
