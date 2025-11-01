import pandas as pd
import requests
from config import TELEGRAM_TOKEN, TELEGRAM_CHAT_ID

def send_message(text):
    """Envoi d’un message Telegram"""
    url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"
    params = {"chat_id": TELEGRAM_CHAT_ID, "text": text, "parse_mode": "Markdown"}
    response = requests.get(url, params=params)
    return response.status_code == 200

print("🤖 Envoi automatique des paris cohérents...")

# Charger les paris finaux
try:
    df = pd.read_csv('../data/processed/final_recommendations.csv')
except FileNotFoundError:
    print("❌ Fichier introuvable : ../data/processed/final_recommendations.csv")
    exit()

if df.empty:
    print("⚠️ Aucun pari à envoyer : le fichier est vide.")
    exit()

sent_count = 0

for _, row in df.iterrows():
    message = (
        f"🏀 **VALUE BET DÉTECTÉ !**\n\n"
        f"📊 *Match :* {row['home_team']} vs {row['away_team']}\n"
        f"💰 *Bookmaker :* {row['bookmaker']}\n"
        f"💸 *Cote :* {row['odds']}\n"
        f"🔥 *Value :* {round(row['value'] * 100, 2)}%\n"
        f"🎯 *Prédiction :* {row['predicted_winner']} (confiance {round(row['confidence'] * 100, 1)}%)"
    )

    if send_message(message):
        sent_count += 1

if sent_count > 0:
    print(f"✅ {sent_count} pari(s) envoyés avec succès sur Telegram !")
else:
    print("⚠️ Aucun message n’a été envoyé.")
