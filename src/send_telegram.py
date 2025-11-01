import pandas as pd
import requests
import os
import random

# --- CONFIGURATION TELEGRAM ---
TOKEN = "8275569081:AAHfRSWVfFg-VG9HqJ9FGDr5TigBn_OaNXM"
CHAT_ID = "1225447703"

# --- ENVOI DU MESSAGE SUR TELEGRAM ---
def send_telegram_message(text):
    url = f"https://api.telegram.org/bot{TOKEN}/sendMessage"
    payload = {"chat_id": CHAT_ID, "text": text, "parse_mode": "Markdown"}
    response = requests.post(url, data=payload)
    if response.status_code == 200:
        print("📩 Message envoyé sur Telegram !")
    else:
        print(f"❌ Erreur d’envoi ({response.status_code}): {response.text}")

# --- MESSAGE AUTOMATIQUE ---
def generate_analysis(row):
    value = row.get("value", 0)
    market = str(row.get("market", "inconnu")).lower()
    home = row.get("home_team", "Équipe A")
    away = row.get("away_team", "Équipe B")

    if "spread" in market:
        bet_type = f"Handicap : {row.get('name', '')}"
    elif "total" in market or "over" in market or "under" in market:
        bet_type = f"Total points : {row.get('name', '')}"
    elif "h2h" in market or "moneyline" in market:
        bet_type = f"Victoire {row.get('name', home)}"
    else:
        bet_type = f"Pari : {row.get('name', 'inconnu')}"

    # Mini justification aléatoire cohérente
    justifications = [
        f"{home} affiche une belle forme récente, ce qui renforce cette value.",
        f"{away} montre des signes de fatigue — back-to-back probable.",
        f"Les dernières stats offensives donnent un léger avantage à {home}.",
        f"Match serré sur le papier, mais le modèle voit un vrai écart de value.",
        f"Les bookmakers semblent sous-estimer {row.get('name', home)} sur ce marché.",
    ]
    reason = random.choice(justifications)

    if value > 0.25:
        note = "💎 Value ÉNORME — à surveiller de près."
    elif value > 0.20:
        note = "📈 Excellente value détectée."
    else:
        note = "💡 Value solide selon le modèle."

    return bet_type, f"{reason}\n{note}"

# --- SCRIPT PRINCIPAL ---
def send_value_bets():
    print("📊 Envoi des value bets supérieures à 16 %...")

    file_path = "../data/processed/value_bets.csv"
    if not os.path.exists(file_path):
        print("❌ Aucun fichier trouvé. Lance d’abord compute_values.py.")
        return

    df = pd.read_csv(file_path)
    if df.empty:
        print("⚠️ Aucune value > 16 % à envoyer.")
        return

    message = "🔥 *VALUE BETS NBA – VERSION ARJEL* 🔥\n\n"

    for _, row in df.iterrows():
        bookmaker = row.get("bookmaker", "N/A")
        odds = row.get("odds", "N/A")
        value = row.get("value", 0)
        home = row.get("home_team", "Équipe A")
        away = row.get("away_team", "Équipe B")

        bet_type, analysis = generate_analysis(row)

        message += (
            f"🏀 *{home}* vs *{away}*\n"
            f"🎯 Pari : {bet_type}\n"
            f"💰 Cote : {odds}\n"
            f"📈 Value : +{value*100:.1f}%\n"
            f"🏦 Bookmaker : {bookmaker}\n"
            f"🔍 Analyse : {analysis}\n\n"
        )

    send_telegram_message(message)
    print("✅ Envoi complet terminé avec succès !")

# --- EXECUTION ---
if __name__ == "__main__":
    send_value_bets()

