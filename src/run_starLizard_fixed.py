# src/run_starLizard_fixed.py
# --- VERSION STABLE / AUTO-DETECTION DES SCRIPTS ---

import argparse
import os
import sys
import subprocess
import traceback
import datetime as dt
import pandas as pd
import csv

BASE = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
SRC  = os.path.join(BASE, "src")
SIM  = os.path.join(SRC, "Simulation")
DATA = os.path.join(BASE, "data")
RAW  = os.path.join(DATA, "raw")
PROC = os.path.join(DATA, "processed")
LOGS = os.path.join(BASE, "logs")

os.makedirs(LOGS, exist_ok=True)

LOG_FILE = os.path.join(LOGS, f"run_{dt.datetime.now().strftime('%Y-%m-%d_%Hh%M')}.txt")

def log(msg: str):
    msg = msg.encode("utf-8", "ignore").decode("utf-8", "ignore")
    print(msg, flush=True)
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(msg + "\n")

def run_py(script_name: str, *args):
    """Exécute un script Python du dossier Simulation"""
    possible = [
        os.path.join(SIM, script_name),
        os.path.join(SIM, script_name.replace("_real", "")),  # fallback
    ]
    script_path = next((p for p in possible if os.path.exists(p)), None)
    if not script_path:
        log(f"[WARN] Script introuvable : {script_name}")
        return
    cmd = [sys.executable, "-Xutf8", script_path] + list(args)
    log(f"→ Exécution : {' '.join(cmd)}")
    try:
        res = subprocess.run(
            cmd, cwd=SRC, capture_output=True, text=True, encoding="utf-8", errors="ignore"
        )
        if res.stdout:
            for line in res.stdout.strip().splitlines():
                log(line)
        if res.returncode != 0:
            if res.stderr:
                log(res.stderr)
            raise RuntimeError(f"Script failed: {script_path}")
    except Exception as e:
        log(f"❌ Erreur d'exécution: {e}")
        raise

def read_csv(path):
    if not os.path.exists(path):
        raise FileNotFoundError(path)
    df = pd.read_csv(path, sep=",", encoding="utf-8", on_bad_lines="skip")
    df.columns = [c.strip() for c in df.columns]
    return df

def write_csv(df, path):
    df.to_csv(path, index=False, sep=",", encoding="utf-8", quoting=csv.QUOTE_MINIMAL)

# -------------------- PIPELINE --------------------

def step_get_games():
    run_py("get_games_real.py")
    path = os.path.join(RAW, "games_today.csv")
    if not os.path.exists(path):
        raise FileNotFoundError("games_today.csv manquant")
    df = read_csv(path)
    write_csv(df, path)
    log(f"[OK] {len(df)} matchs du jour enregistrés.")
    return df

def step_update_all():
    # Auto-détection de la version dispo
    run_py("update_all_real.py")

def step_player_proj():
    run_py("simulate_player_projections.py")
    path = os.path.join(PROC, "projected_player_stats.csv")
    if os.path.exists(path):
        df = read_csv(path)
        write_csv(df, path)
        log(f"[OK] {len(df)} projections joueurs.")
    return path

def step_value_bets_teams():
    run_py("compute_values_real.py")
    path = os.path.join(PROC, "value_bets_real.csv")
    if os.path.exists(path):
        df = read_csv(path)
        write_csv(df, path)
        log(f"[OK] {len(df)} value bets équipes.")
    else:
        log("[WARN] Aucun fichier value_bets_real.csv trouvé.")

def step_analyze_player_valuebets(min_value):
    proj = os.path.join(PROC, "projected_player_stats.csv")
    odds = os.path.join(RAW, "odds_players_today.csv")
    games = os.path.join(RAW, "games_today.csv")
    out = os.path.join(PROC, "player_value_bets.csv")
    if not os.path.exists(proj) or not os.path.exists(odds):
        log("[WARN] Fichiers nécessaires aux value bets joueurs manquants.")
        return
    run_py(
        "analyze_player_valuebets.py",
        "--projections", proj,
        "--odds", odds,
        "--games", games,
        "--out", out,
        "--min-value", str(min_value)
    )
    if os.path.exists(out):
        df = read_csv(out)
        write_csv(df, out)
        log(f"[OK] {len(df)} value bets joueurs sauvegardés.")

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--date", default="today")
    parser.add_argument("--min-value", type=float, default=1.5)
    parser.add_argument("--keep-fr", action="store_true")
    args = parser.parse_args()

    log("=== StarLizard NBA - VERSION STABLE UTF-8 ===")
    log(f"Date : {args.date}")
    try:
        step_get_games()
        step_update_all()
        step_player_proj()
        step_value_bets_teams()
        step_analyze_player_valuebets(args.min_value)
        log("✅ Pipeline complet terminé sans erreur.")
    except Exception as e:
        log("❌ ERREUR FATALE")
        log(str(e))
        log(traceback.format_exc())
        sys.exit(1)

if __name__ == "__main__":
    main()
