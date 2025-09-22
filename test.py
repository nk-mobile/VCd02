import requests

# Настройки
TELEGRAM_BOT_TOKEN = "8304556452:AAE6fHg6_nQ46pFqjy_0DOc8wTkuVjA7Q20"  # Замени на токен своего бота!
TELEGRAM_CHAT_ID = 890904904
MESSAGE = "Привет!"

# URL для отправки сообщения через Telegram Bot API
url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"

# Параметры запроса
params = {
    'chat_id': TELEGRAM_CHAT_ID,
    'text': MESSAGE
}

# Отправка запроса
response = requests.post(url, data=params)

# Проверка результата
if response.status_code == 200:
    print("✅ Сообщение успешно отправлено!")
else:
    print("❌ Ошибка при отправке:", response.text)