import os
import time
import subprocess
import requests

# === Configuration Telegram ===
TELEGRAM_TOKEN = "8275569081:AAhFRSWVffg-VG9HqJ9FGDr5TigBn_OaNXM"
CHAT_ID = "1225447703"

def send_telegram_message(message):
    """Envoie un message Telegram à l'utilisateur"""
    url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"
    payload = {"chat_id": CHAT_ID, "text": message}
    try:
        requests.post(url, json=payload)
        print("📩 Message envoyé sur Telegram !")
    except Exception as e:
        print("❌ Erreur envoi Telegram :", e)

# === Script principal ===
def main():
    while True:
        try:
            print("\n==============================")
            print("🚀 Mise à jour quotidienne NBA")
            print("==============================\n")

            # Étape 1 - Téléchargement des matchs et boxscores
            subprocess.run(["python", "update_all.py"], check=True)

            # Étape 2 - Fusion des datasets
            subprocess.run(["python", "merge_datasets.py"], check=True)

            # Étape 3 - Nettoyage et analyse
            subprocess.run(["python", "analyze_data.py"], check=True)

            # Étape 4 - Entraînement du modèle
            subprocess.run(["python", "train_model.py"], check=True)

            # Étape 5 - Prédictions
            subprocess.run(["python", "predict_games.py"], check=True)

            # Envoi d’un message Telegram quand tout est OK
            send_telegram_message("✅ StarLizard NBA Bot : les données ont été mises à jour et les nouvelles prédictions sont prêtes 🔮🏀")

            print("\n✅ Tâche complète : les prédictions ont été générées avec succès.")
            print("⏳ Prochaine mise à jour dans 1 heure.\n")

        except Exception as e:
            error_msg = f"❌ Erreur pendant la mise à jour : {e}"
            print(error_msg)
            send_telegram_message(error_msg)

        # Attente d’1 heure avant le prochain cycle
        time.sleep(3600)


if __name__ == "__main__":
    main()
