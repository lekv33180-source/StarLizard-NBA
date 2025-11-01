import os
import subprocess
import datetime
import sys

# === CONFIGURATION ===
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data", "processed")

print("🏀 === PIPELINE NBA STARLIZARD 2025–26 ===")
print("📅 Date d’exécution :", datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
print("────────────────────────────────────────────")

# === Vérification des fichiers critiques ===
required_files = [
    "Simulation/player_profiles_fast.py",
    "Simulation/player_profiles_auto.py",
    "Simulation/compute_values.py",
    "Simulation/predict_games.py",
    "get_games.py",
    "get_odds.py"
]

missing = [f for f in required_files if not os.path.exists(os.path.join(BASE_DIR, f))]
if missing:
    print("❌ Fichiers manquants :", missing)
    sys.exit(1)

# === 1. Récupération du calendrier NBA du jour ===
print("\n📅 [1/6] Récupération des matchs NBA du jour...")
subprocess.run(["python", os.path.join(BASE_DIR, "get_games.py")], check=True)

# === 2. Récupération / mise à jour des cotes ===
print("\n💸 [2/6] Téléchargement / mise à jour des cotes...")
subprocess.run(["python", os.path.join(BASE_DIR, "get_odds.py")], check=True)

# === 3. Génération des profils joueurs ===
print("\n👤 [3/6] Génération des profils joueurs (rapide)...")
subprocess.run(["python", os.path.join(BASE_DIR, "Simulation", "player_profiles_fast.py")], check=True)

# === 4. Calcul des valeurs / Value Bets ===
print("\n📊 [4/6] Calcul des value bets...")
subprocess.run(["python", os.path.join(BASE_DIR, "Simulation", "compute_values.py")], check=True)

# === 5. Simulation et prédiction des matchs ===
print("\n🔮 [5/6] Simulation des matchs NBA à venir...")
subprocess.run(["python", os.path.join(BASE_DIR, "Simulation", "predict_games.py")], check=True)

# === 6. Envoi / résumé des bets ===
final_file = os.path.join(DATA_DIR, "predicted_games.csv")
if os.path.exists(final_file):
    print("\n📤 [6/6] Envoi des paris finaux...")
    send_script = os.path.join(BASE_DIR, "send_final_bets.py") if os.path.exists(os.path.join(BASE_DIR, "send_final_bets.py")) else os.path.join(BASE_DIR, "send_telegram.py")
    subprocess.run(["python", send_script], check=True)
else:
    print("\n⚠️ Aucun fichier de prédiction trouvé, étape d’envoi ignorée.")

# === Résumé ===
print("\n✅ PIPELINE NBA 2025–26 TERMINÉ AVEC SUCCÈS !")
print("📁 Données finales enregistrées dans :", final_file)
print("────────────────────────────────────────────")
