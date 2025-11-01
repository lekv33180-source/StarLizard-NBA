# -*- coding: utf-8 -*-
import argparse, os, pandas as pd, numpy as np

def parse_args():
    ap = argparse.ArgumentParser()
    ap.add_argument("--games", required=True)
    ap.add_argument("--odds",  required=True)
    ap.add_argument("--out",   required=True)
    return ap.parse_args()

def norm(s): return (str(s) if pd.notna(s) else "").strip()

def implied_prob(odds):
    with np.errstate(divide='ignore', invalid='ignore'):
        return 1.0 / np.array(odds, dtype=float)

def load_csv(path, must=True):
    if not os.path.exists(path):
        if must: raise FileNotFoundError(path)
        return pd.DataFrame()
    return pd.read_csv(path)

def main():
    a = parse_args()
    games = load_csv(a.games).copy()
    odds  = load_csv(a.odds).copy()

    for c in ["home_team","away_team"]:
        if c in games: games[c] = games[c].map(norm)
        if c in odds:  odds[c]  = odds[c].map(norm)

    # Profils équipes facultatifs (si présents)
    teams = load_csv(os.path.join(os.path.dirname(a.out), "team_profiles.csv"), must=False)
    if not teams.empty:
        key = None
        for cand in ["TEAM","TEAM_NAME","team","name"]:
            if cand in teams.columns:
                key = cand; break
        if key != "TEAM":
            teams["TEAM"] = teams[key]
        teams["TEAM"] = teams["TEAM"].map(norm)

    df = games.merge(odds, on=["home_team","away_team"], how="left")

    if not teams.empty:
        df = df.merge(teams[["TEAM","OFF_RATING","DEF_RATING"]].rename(columns={"TEAM":"home_team"}),
                      on="home_team", how="left")
        df = df.merge(teams[["TEAM","OFF_RATING","DEF_RATING"]].rename(columns={"TEAM":"away_team"}),
                      on="away_team", how="left", suffixes=("","_AWAY"))
        def strength(off, deff):
            try: return float(off) - float(deff)
            except: return 0.0
        home_s = df.apply(lambda r: strength(r.get("OFF_RATING",0), r.get("DEF_RATING",0)), axis=1)
        away_s = df.apply(lambda r: strength(r.get("OFF_RATING_AWAY",0), r.get("DEF_RATING_AWAY",0)), axis=1)
        diff = home_s - away_s
        prob_home = 1/(1+np.exp(-diff/10.0))
    else:
        # sans ratings: prob égales (baseline)
        prob_home = np.full(len(df), 0.5, dtype=float)

    prob_away = 1 - prob_home
    mkt_home = implied_prob(df["odds_home"])
    mkt_away = implied_prob(df["odds_away"])

    df["PRED_HOME"] = np.round(prob_home*100,2)
    df["PRED_AWAY"] = np.round(prob_away*100,2)
    df["VALUE_HOME"] = np.round((prob_home - mkt_home)*100,4)
    df["VALUE_AWAY"] = np.round((prob_away - mkt_away)*100,4)
    df["RECOMMENDATION"] = np.where(df["VALUE_HOME"]>df["VALUE_AWAY"],
                                    np.where(df["VALUE_HOME"]>0,"BET HOME","NO BET"),
                                    np.where(df["VALUE_AWAY"]>0,"BET AWAY","NO BET"))

    os.makedirs(os.path.dirname(a.out), exist_ok=True)
    cols = ["home_team","away_team","odds_home","odds_away",
            "PRED_HOME","PRED_AWAY","VALUE_HOME","VALUE_AWAY","RECOMMENDATION"]
    df.to_csv(a.out, index=False, columns=cols, encoding="utf-8")
    print(f"[OK] Value bets équipes -> {a.out}")

if __name__ == "__main__":
    main()
