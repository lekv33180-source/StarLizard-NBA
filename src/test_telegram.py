import requests
from config import TELEGRAM_TOKEN, TELEGRAM_CHAT_ID

message = "✅ Test réussi ! Ton bot Telegram fonctionne bien 🔥"

url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"
params = {"chat_id": TELEGRAM_CHAT_ID, "text": message}

response = requests.get(url, params=params)
print("Statut :", response.status_code)
print("Réponse :", response.text)

