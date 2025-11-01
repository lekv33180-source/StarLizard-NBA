# -*- coding: utf-8 -*-
"""
Runner unifié StarLizard – NBA
Exécute, dans l'ordre, les étapes de la pipeline avec barre d'avancement globale,
gestion d'encodage Windows/UTF-8, logs, et détection auto des scripts présents.

Usage :
  python -X utf8 src/Simulation/run_starLizard_fixed.py --date today --min-value 1.5 --keep-fr

Arguments clés :
  --date         "today" (par défaut) ou "YYYY-MM-DD"
  --min-value    seuil de value pour les bets joueurs (ex: 1.5)
  --keep-fr      force l'interface FR dans la sortie (texte uniquement)
"""
from __future__ import annotations

import argparse
import datetime as dt
import os
import sys
import subprocess
import traceback
from pathlib import Path
from time import perf_counter

# Barre d’avancement globale
try:
    from tqdm import tqdm
except ImportError:
    tqdm = None  # on gère le fallback

# ---------------------------------------------------------------------------------------
# Utilitaires
# ---------------------------------------------------------------------------------------

ROOT = Path(__file__).resolve().parents[2]  # .../Projet Lizard NBA
SRC = ROOT / "src" / "Simulation"
RAW = ROOT / "data" / "raw"
PROCESSED = ROOT / "data" / "processed"
LOGS = ROOT / "logs"

def shquote(p: Path | str) -> str:
    """Quote simple pour subprocess sous Windows."""
    s = str(p)
    if " " in s or "(" in s or ")" in s:
        return f'"{s}"'
    return s

def ensure_dirs():
    for d in [RAW, PROCESSED, LOGS]:
        d.mkdir(parents=True, exist_ok=True)

def py(args: list[str], env=None) -> int:
    """Appelle Python avec -X utf8 pour éviter CP1252."""
    cmd = [sys.executable, "-X", "utf8"] + args
    return subprocess.call(cmd, shell=False, env=env)

def exists(rel: str) -> bool:
    return (SRC / rel).exists()

def log(msg: str):
    print(msg, flush=True)

def step_header(title: str):
    log("\n" + "═" * 78)
    log(f"▶ {title}")
    log("─" * 78)

# ---------------------------------------------------------------------------------------
# Étapes (chaque étape renvoie True/False et peut lever en cas d'erreur fatale)
# ---------------------------------------------------------------------------------------

def step_get_games(date_str: str) -> bool:
    """
    Exécute get_games_real.py pour générer data/raw/games_today.csv (ou date fixée).
    """
    script = "get_games_real.py"
    if not exists(script):
        log(f"[WARN] Script absent : {script} (étape sautée)")
        return False

    step_header("Récupération des matchs NBA réels")
    args = [str(SRC / script)]
    if date_str and date_str != "today":
        args += ["--date", date_str]
    rc = py(args)
    if rc != 0:
        raise RuntimeError(f"Échec {script} (rc={rc})")
    return True

def step_get_odds_teams(date_str: str) -> bool:
    """
    Exécute get_odds_real.py si présent → data/raw/odds_today.csv
    """
    script = "get_odds_real.py"
    if not exists(script):
        log(f"[WARN] Script absent : {script} (étape cotes équipes sautée)")
        return False

    step_header("Récupération des cotes équipes")
    args = [str(SRC / script)]
    if date_str and date_str != "today":
        args += ["--date", date_str]
    rc = py(args)
    if rc != 0:
        raise RuntimeError(f"Échec {script} (rc={rc})")
    return True

def step_get_odds_players(date_str: str) -> bool:
    """
    Exécute get_odds_players_real.py si présent → data/raw/odds_players_today.csv
    """
    script = "get_odds_players_real.py"
    if not exists(script):
        log(f"[WARN] Script absent : {script} (étape cotes joueurs sautée)")
        return False

    step_header("Récupération des cotes joueurs")
    args = [str(SRC / script)]
    if date_str and date_str != "today":
        args += ["--date", date_str]
    rc = py(args)
    if rc != 0:
        raise RuntimeError(f"Échec {script} (rc={rc})")
    return True

def step_player_projections(date_str: str) -> bool:
    """
    Exécute simulate_player_projections.py → projected_player_stats.csv
    """
    script = "simulate_player_projections.py"
    if not exists(script):
        log(f"[WARN] Script absent : {script} (projections joueurs sautée)")
        return False

    step_header("Simulation des projections joueur par joueur")
    args = [str(SRC / script)]
    if date_str and date_str != "today":
        args += ["--date", date_str]
    rc = py(args)
    if rc != 0:
        raise RuntimeError(f"Échec {script} (rc={rc})")
    # sanity check output
    out = PROCESSED / "projected_player_stats.csv"
    if not out.exists() or out.stat().st_size == 0:
        raise RuntimeError(f"Sortie manquante/vide : {out}")
    log(f"[OK] Projections joueurs → {out}")
    return True

def step_analyze_player_valuebets(min_value: float, date_str: str) -> bool:
    """
    Exécute analyze_player_valuebets.py si odds joueurs + projections existent.
    """
    script = "analyze_player_valuebets.py"
    if not exists(script):
        log(f"[WARN] Script absent : {script} (value bets joueurs sautée)")
        return False

    projections = PROCESSED / "projected_player_stats.csv"
    odds_players = RAW / "odds_players_today.csv"
    games = RAW / "games_today.csv"

    if not projections.exists():
        log("[WARN] Pas de projections joueurs → étape sautée")
        return False
    if not odds_players.exists() or odds_players.stat().st_size == 0:
        log("[WARN] Pas de cotes joueurs → étape sautée")
        return False
    if not games.exists():
        log("[WARN] Pas de fichier games_today.csv → étape sautée")
        return False

    step_header("Analyse des value bets joueurs")
    out = PROCESSED / "player_value_bets.csv"
    args = [
        str(SRC / script),
        "--projections", str(projections),
        "--odds", str(odds_players),
        "--games", str(games),
        "--out", str(out),
        "--min-value", str(min_value),
    ]
    rc = py(args)
    if rc != 0:
        raise RuntimeError(f"Échec {script} (rc={rc})")
    if not out.exists() or out.stat().st_size == 0:
        raise RuntimeError(f"Sortie manquante/vide : {out}")
    log(f"[OK] Value bets joueurs → {out}")
    return True

def step_compute_values_real(date_str: str) -> bool:
    """
    Exécute compute_values_real.py (intègre blessures/absences) → value_bets_real.csv
    """
    script = "compute_values_real.py"
    if not exists(script):
        log(f"[WARN] Script absent : {script} (value bets équipes sautée)")
        return False

    step_header("Compute Values (réel) – intégration blessures/absences")
    args = [str(SRC / script)]
    if date_str and date_str != "today":
        args += ["--date", date_str]
    rc = py(args)
    if rc != 0:
        raise RuntimeError(f"Échec {script} (rc={rc})")
    out = PROCESSED / "value_bets_real.csv"
    if not out.exists() or out.stat().st_size == 0:
        raise RuntimeError(f"Sortie manquante/vide : {out}")
    log(f"[OK] Value bets équipes → {out}")
    return True

def step_send_summary() -> bool:
    """
    Exécute send_final_bets_real.py si présent (poster/formatter le résumé).
    """
    script = "send_final_bets_real.py"
    if not exists(script):
        log(f"[WARN] Script absent : {script} (envoi/synthèse sautée)")
        return False

    step_header("Envoi / Synthèse finale des bets")
    rc = py([str(SRC / script)])
    if rc != 0:
        raise RuntimeError(f"Échec {script} (rc={rc})")
    # Pas d'exigence particulière sur la sortie (souvent Telegram/texte)
    return True

# ---------------------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------------------

def main():
    parser = argparse.ArgumentParser(description="Runner unifié StarLizard NBA")
    parser.add_argument("--date", default="today", help='"today" ou YYYY-MM-DD')
    parser.add_argument("--min-value", type=float, default=1.5,
                        help="Seuil de value pour les bets joueurs")
    parser.add_argument("--keep-fr", action="store_true",
                        help="Sortie console en FR (info seulement)")
    args = parser.parse_args()

    ensure_dirs()

    # Validation date si fournie
    date_str = args.date
    if date_str != "today":
        try:
            dt.datetime.strptime(date_str, "%Y-%m-%d")
        except ValueError:
            raise SystemExit("Format de --date invalide. Attendu: YYYY-MM-DD ou 'today'.")

    steps = [
        ("Récupération matchs", lambda: step_get_games(date_str)),
        ("Cotes équipes (opt)", lambda: step_get_odds_teams(date_str)),
        ("Cotes joueurs (opt)", lambda: step_get_odds_players(date_str)),
        ("Projections joueurs", lambda: step_player_projections(date_str)),
        ("Value bets joueurs (opt)", lambda: step_analyze_player_valuebets(args.min_value, date_str)),
        ("Value bets équipes", lambda: step_compute_values_real(date_str)),
        ("Synthèse/Envoi (opt)", step_send_summary),
    ]

    total = len(steps)
    start = perf_counter()
    log("★ StarLizard NBA — RUN FIXED UTF-8")
    log(f"Date cible: {date_str} | Min value joueurs: {args.min_value}")
    log(f"Projet: {ROOT}")

    # Barre d’avancement globale
    if tqdm:
        pbar = tqdm(total=total, ncols=80, bar_format="{l_bar}{bar}| {n}/{total}")
    else:
        pbar = None

    ok_count = 0
    try:
        for label, fn in steps:
            try:
                if pbar:
                    pbar.set_description_str(label[:30])
                done = fn()  # peut être False si étape optionnelle absente
                ok_count += 1
            except Exception as e:
                # Étape critique : on arrête tout
                if pbar:
                    pbar.close()
                log("\n[ERREUR FATALE]")
                log(f"Étape échouée: {label}")
                log(str(e))
                log("\nTraceback:")
                traceback.print_exc()
                raise SystemExit(1)
            finally:
                if pbar:
                    pbar.update(1)

        if pbar:
            pbar.close()
    finally:
        duration = perf_counter() - start
        log("\n" + "═" * 78)
        log("RÉSUMÉ FINAL")
        log("- Projections joueurs : " + str((PROCESSED / "projected_player_stats.csv").resolve()))
        if (PROCESSED / "player_value_bets.csv").exists():
            log("- Value bets joueurs : " + str((PROCESSED / "player_value_bets.csv").resolve()))
        if (PROCESSED / "value_bets_real.csv").exists():
            log("- Value bets équipes : " + str((PROCESSED / "value_bets_real.csv").resolve()))
        log(f"- Étapes complétées : {ok_count}/{total}")
        log(f"- Durée totale : {duration:0.1f}s")
        log("═" * 78)


if __name__ == "__main__":
    # Force l’UTF-8 si jamais l’utilisateur oublie -X utf8
    if os.name == "nt":
        os.environ.setdefault("PYTHONUTF8", "1")
    main()
