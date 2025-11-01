import pandas as pd
from pathlib import Path

# === CONFIG ===
DATA_PATH = Path("C:/Users/killian/Desktop/Projet Lizard NBA/data/processed")
OFFENSE_FILE = DATA_PATH / "team_offense_profiles.csv"
DEFENSE_FILE = DATA_PATH / "team_defense_profiles.csv"
OUTPUT_FILE = DATA_PATH / "team_profiles.csv"

# === FONCTION DE CLASSEMENT GLOBAL ===
def global_tier(rating):
    if rating >= 110:
        return "Élite"
    elif rating >= 106:
        return "Contender"
    elif rating >= 102:
        return "Solide"
    elif rating >= 98:
        return "Moyenne"
    else:
        return "Faible"

# === FUSION ===
print("🔁 Fusion des profils offensifs et défensifs...")
off = pd.read_csv(OFFENSE_FILE)
defn = pd.read_csv(DEFENSE_FILE)

merged = pd.merge(off, defn, on=["TEAM_ID", "TEAM_NAME", "TEAM_ABBREVIATION"], how="inner")

# === CALCUL GLOBAL RÉALISTE ===
# (Offensive Rating élevé = bon ; Defensive Rating faible = bon)
# => On renverse le DEF_RATING et on applique une pondération 60/40
merged["ADJUSTED_DEF"] = 200 - merged["DEF_RATING"]
merged["GLOBAL_RATING"] = (merged["OFF_RATING"] * 0.6) + (merged["ADJUSTED_DEF"] * 0.4)

# === CATÉGORISATION ET CLASSEMENT ===
merged["GLOBAL_TIER"] = merged["GLOBAL_RATING"].apply(global_tier)
merged = merged.sort_values(by="GLOBAL_RATING", ascending=False).reset_index(drop=True)
merged["GLOBAL_RANK"] = merged.index + 1

# === EXPORT ===
merged.to_csv(OUTPUT_FILE, index=False)
print(f"📁 Fichier fusionné et classé sauvegardé : {OUTPUT_FILE}\n")

# === APERÇU ===
print("🏆 Top 10 – Classement global réaliste :")
print(merged[[
    "GLOBAL_RANK", "TEAM_NAME", "TEAM_ABBREVIATION",
    "OFF_RATING", "DEF_RATING", "GLOBAL_RATING",
    "GLOBAL_TIER", "OFFENSE_TIER", "DEFENSE_TIER"
]].head(10))

print("\n✅ Fusion complète : les ratings globaux NBA 2025–26 sont maintenant pondérés 60/40 et reflètent la vraie valeur attaque/défense !")
