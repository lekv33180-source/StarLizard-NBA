import os, pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
RAW = os.path.join(ROOT, "data", "raw")
PRO = os.path.join(ROOT, "data", "processed")
os.makedirs(PRO, exist_ok=True)

def safe_load(name):
    path = os.path.join(RAW, name)
    if not os.path.exists(path):
        print(f"[WARN] {name} absent, création vide")
        pd.DataFrame().to_csv(path, index=False)
    return pd.read_csv(path)

def _to_min(x):
    if isinstance(x, str) and ":" in x:
        m, s = x.split(":")
        return float(m) + float(s)/60
    return pd.to_numeric(x, errors="coerce")

def main():
    print("\n--- Prétraitement ---")
    sched = safe_load("games_today.csv")
    teams = safe_load("team_ratings.csv")
    logs = safe_load("player_game_logs.csv")

    if not len(logs):
        print("[WARN] Pas de logs joueurs — fin préprocess")
        return

    logs["MIN"] = logs["MIN"].apply(_to_min)
    for n in [5,10,20]:
        for c in ["PTS","REB","AST","MIN"]:
            logs[f"{c}_r{n}"] = logs.groupby("PLAYER_ID")[c].rolling(n).mean().reset_index(0,drop=True)
    pfeat = logs.groupby("PLAYER_ID").tail(1)
    pfeat.to_csv(os.path.join(PRO, "players_today_features.csv"), index=False)
    teams.to_csv(os.path.join(PRO, "games_today_features.csv"), index=False)

    print("[OK] Préprocess terminé")

if __name__ == "__main__":
    main()
