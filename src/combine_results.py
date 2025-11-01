import pandas as pd
import os
from difflib import get_close_matches

def normalize_team_name(name):
    """Uniformise les noms d'équipes entre fichiers."""
    if not isinstance(name, str):
        return name
    name = name.strip().replace('.', '').lower()
    replacements = {
        'la clippers': 'los angeles clippers',
        'la lakers': 'los angeles lakers',
        'ny knicks': 'new york knicks',
        'ny nets': 'brooklyn nets',
        'okc thunder': 'oklahoma city thunder',
    }
    return replacements.get(name, name)

def combine_results():
    print("🔄 Fusion intelligente des prédictions et des value bets...")

    value_path = "../data/processed/value_bets.csv"
    preds_path = "../data/processed/predictions.csv"
    output_path = "../data/processed/final_recommendations.csv"

    if not os.path.exists(value_path) or not os.path.exists(preds_path):
        print("❌ Fichiers nécessaires introuvables.")
        return

    values = pd.read_csv(value_path)
    preds = pd.read_csv(preds_path)

    # Normaliser les colonnes
    values.columns = [c.lower() for c in values.columns]
    preds.columns = [c.lower() for c in preds.columns]

    # Normalisation des noms d’équipes
    for df in [values, preds]:
        df['home_team'] = df['home_team'].map(normalize_team_name)
        df['away_team'] = df['away_team'].map(normalize_team_name)

    # Vérification des équipes disponibles
    value_teams = sorted(set(values["home_team"].dropna()) | set(values["away_team"].dropna()))
    preds_teams = sorted(set(preds["home_team"].dropna()) | set(preds["away_team"].dropna()))

    unmatched = [t for t in value_teams if not get_close_matches(t, preds_teams, n=1, cutoff=0.8)]
    if unmatched:
        print(f"⚠️ Équipes non reconnues dans les prédictions : {unmatched}")

    # Mapping intelligent via fuzzy matching
    team_map = {}
    for team in value_teams:
        match = get_close_matches(team, preds_teams, n=1, cutoff=0.8)
        if match:
            team_map[team] = match[0]

    values["home_team"] = values["home_team"].map(team_map).fillna(values["home_team"])
    values["away_team"] = values["away_team"].map(team_map).fillna(values["away_team"])

    # Fusion finale
    merged = pd.merge(values, preds, on=["home_team", "away_team"], how="inner")

    merged = merged[merged["value"] >= 0.16]

    if len(merged) == 0:
        print("⚠️ Aucun pari cohérent trouvé après fusion (probablement dû aux équipes ou aux values trop faibles).")
    else:
        print(f"✅ {len(merged)} paris cohérents trouvés après fusion.")

    merged.to_csv(output_path, index=False)
    print(f"💾 Fichier fusionné enregistré dans {output_path}")

if __name__ == "__main__":
    combine_results()


