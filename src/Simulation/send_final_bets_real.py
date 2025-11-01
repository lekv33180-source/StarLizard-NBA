# send_final_bets_real.py — résumé clair des paris du jour
import pandas as pd

bets_path = "../data/processed/value_bets_real.csv"

print("📩 Chargement du fichier de value bets...")
bets = pd.read_csv(bets_path)

# Filtrage : on ne garde que les paris recommandés
bets = bets[bets["RECOMMENDATION"].isin(["BET HOME", "BET AWAY"])]

if bets.empty:
    print("⚠️ Aucun value bet détecté aujourd’hui.")
else:
    print(f"✅ {len(bets)} value bets trouvés :\n")
    for _, row in bets.iterrows():
        print(f"🏀 {row['home_team']} vs {row['away_team']}")
        print(f"   🧮 Cotes : {row['odds_home']} / {row['odds_away']}")
        print(f"   📊 Probabilités : {row['PRED_HOME']:.2f}% / {row['PRED_AWAY']:.2f}%")
        print(f"   💰 Valeurs : {row['VALUE_HOME']:.2f} / {row['VALUE_AWAY']:.2f}")
        print(f"   🎯 Recommandation : {row['RECOMMENDATION']}\n")

    # Sauvegarde simplifiée
    summary_path = "../data/processed/final_bets_summary.txt"
    bets.to_csv(summary_path, index=False)
    print(f"💾 Résumé enregistré : {summary_path}")
