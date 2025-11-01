# -*- coding: utf-8 -*-
"""
run_starLizard_fixed.py
Pipeline jour J : calendrier -> cotes -> injuries -> preprocessing -> projections joueurs/équipes -> value bets -> QA.
Exécution (exemples) :
  python src/Simulation/run_starLizard_fixed.py --date today --min-value 1.5
ENV requis :
  THEODDS_API_KEY (pour les cotes)
"""
import argparse, subprocess as sp, sys, datetime as dt
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RAW  = ROOT / "data" / "raw"
PRO  = ROOT / "data" / "processed"
RAW.mkdir(parents=True, exist_ok=True)
PRO.mkdir(parents=True, exist_ok=True)

def sh(cmd):
    sp.run(cmd, check=True)

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--date", default="today", help="YYYY-MM-DD ou today")
    p.add_argument("--min-value", type=float, default=1.5)
    args = p.parse_args()

    date_str = dt.datetime.utcnow().date().isoformat() if args.date=="today" else args.date
    season = "2025-26"

    print("★ StarLizard NBA — RUN (UTF-8)")
    print(f"Date cible: {date_str} | Saison: {season} | Min value joueurs: {args.min_value}")
    print(f"Projet: {ROOT}")

    try:
        # 1) Matchs du jour (réels)
        print("\n▷ Récupération des matchs NBA réels…")
        sh([sys.executable, str(ROOT/"src/Simulation/get_games_real.py"),
            "--date", date_str, "--out", str(RAW/"games_today.csv")])

        # 2) Cotes réelles (équipe)
        print("\n▷ Récupération des cotes équipes…")
        sh([sys.executable, str(ROOT/"src/Simulation/get_odds_real.py"),
            "--date", date_str,
            "--games", str(RAW/"games_today.csv"),
            "--out",   str(RAW/"odds_today.csv")])

        # 3) Injuries réelles (ESPN)
        print("\n▷ Récupération des blessures (ESPN)…")
        sh([sys.executable, str(ROOT/"src/Simulation/get_injuries_real.py"),
            "--date", date_str, "--out", str(RAW/"injuries_today.csv")])

        # 4) Préprocessing (ratings/pace, features match)
        print("\n▷ Préprocessing & ratings…")
        sh([sys.executable, str(ROOT/"src/Data/preprocess_data.py"),
            "--season", season,
            "--games", str(RAW/"games_today.csv"),
            "--injuries", str(RAW/"injuries_today.csv"),
            "--out-features", str(PRO/"games_today_features.csv"),
            "--out-team-ratings", str(RAW/"team_ratings.csv")])

        # 5) Projections joueurs (réelles, à partir logs 2025-26)
        print("\n▷ Projections joueurs…")
        sh([sys.executable, str(ROOT/"src/Simulation/simulate_player_projections.py"),
            "--season", season,
            "--date", date_str,
            "--injuries", str(RAW/"injuries_today.csv"),
            "--out", str(PRO/"projected_player_stats.csv")])

        # 6) Projections équipes
        print("\n▷ Projections équipes…")
        sh([sys.executable, str(ROOT/"src/Simulation/predict_team_perf.py"),
            "--season", season,
            "--features", str(PRO/"games_today_features.csv"),
            "--out", str(PRO/"projected_team_stats.csv")])

        # 7) Value bets (réels)
        print("\n▷ Value bets…")
        sh([sys.executable, str(ROOT/"src/Simulation/analyze_valuebets_real.py"),
            "--projections", str(PRO/"projected_player_stats.csv"),
            "--odds", str(RAW/"odds_today.csv"),
            "--games", str(RAW/"games_today.csv"),
            "--out", str(PRO/"value_bets_real.csv"),
            "--min-value", str(args.min_value)])

        # 8) QA
        print("\n▷ QA CSV…")
        sh([sys.executable, str(ROOT/"src/qa/fix_and_verify.py"),
            "--projections", str(PRO/"projected_player_stats.csv"),
            "--odds", str(RAW/"odds_today.csv"),
            "--games", str(RAW/"games_today.csv"),
            "--out", str(PRO/"qa_report_today.csv")])

    except sp.CalledProcessError as e:
        print("\n[ERREUR FATALE] étape échouée.")
        print("Commande:", " ".join(map(str, e.cmd)))
        sys.exit(1)

    print("\n— RÉSUMÉ FINAL —")
    print(f"* Matches : {RAW/'games_today.csv'}")
    print(f"* Ratings : {RAW/'team_ratings.csv'}")
    print(f"* Proj J : {PRO/'projected_player_stats.csv'}")
    print(f"* Proj T : {PRO/'projected_team_stats.csv'}")
    print(f"* Bets T : {PRO/'value_bets_real.csv'}")
    print("OK ✅")

if __name__ == "__main__":
    main()
