import pandas as pd
import numpy as np
import os

def compute_team_context():
    print("🩺 Analyse de la forme et de la fatigue des équipes...")
    stats_path = "../data/processed/team_stats.csv"
    injuries_path = "../data/raw/injuries.csv"
    output_path = "../data/processed/team_context.csv"

    if not os.path.exists(stats_path):
        print("❌ Fichier team_stats.csv introuvable.")
        return

    df = pd.read_csv(stats_path)
    df["GAME_DATE"] = pd.to_datetime(df["GAME_DATE"])
    df.sort_values(by=["TEAM_NAME", "GAME_DATE"], inplace=True)

    teams = []
    for team, group in df.groupby("TEAM_NAME"):
        group = group.tail(5)
        form_score = (group["PLUS_MINUS"].mean() + group["WL"].map({"W": 1, "L": 0}).mean()) / 2
        teams.append({"TEAM_NAME": team, "form_score": round(form_score, 3)})

    context_df = pd.DataFrame(teams)

    # 💀 Blessures (si fichier dispo)
    if os.path.exists(injuries_path):
        inj = pd.read_csv(injuries_path)
        inj["team"] = inj["team"].str.strip()
        inj_count = inj.groupby("team").size().reset_index(name="injured_players")
        context_df = context_df.merge(inj_count, how="left", left_on="TEAM_NAME", right_on="team").fillna(0)
        context_df["injury_penalty"] = context_df["injured_players"] * 0.05
        context_df.drop(columns=["team", "injured_players"], inplace=True)
    else:
        context_df["injury_penalty"] = 0

    # 💤 Fatigue : back-to-back
    df["prev_date"] = df.groupby("TEAM_NAME")["GAME_DATE"].shift(1)
    df["days_rest"] = (df["GAME_DATE"] - df["prev_date"]).dt.days
    fatigue = df.groupby("TEAM_NAME")["days_rest"].last().reset_index()
    fatigue["fatigue_penalty"] = np.where(fatigue["days_rest"] <= 1, 0.1, 0)
    context_df = context_df.merge(fatigue[["TEAM_NAME", "fatigue_penalty"]], on="TEAM_NAME", how="left")

    context_df["total_adjustment"] = 1 - (context_df["injury_penalty"] + context_df["fatigue_penalty"])
    context_df.to_csv(output_path, index=False)
    print(f"✅ Contexte des équipes enregistré dans {output_path}")

if __name__ == "__main__":
    compute_team_context()

