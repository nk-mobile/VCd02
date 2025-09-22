import os
import logging
import time
from dotenv import load_dotenv
from openai import OpenAI
import telebot

# Загружаем переменные окружения
load_dotenv()

# Настройка логирования
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Получаем токены из переменных окружения
TELEGRAM_BOT_TOKEN = os.getenv('TELEGRAM_BOT_TOKEN')
OPENAI_API_KEY = os.getenv('OPENAI_API_KEY')
# OPENAI_BASE_URL = os.getenv('OPENAI_BASE_URL', 'https://openai.api.proxyapi.ru/v1')

# Проверяем наличие необходимых токенов
if not TELEGRAM_BOT_TOKEN:
    raise ValueError("TELEGRAM_BOT_TOKEN не найден в переменных окружения")
if not OPENAI_API_KEY:
    raise ValueError("OPENAI_API_KEY не найден в переменных окружения")

# Инициализируем OpenAI клиент
client = OpenAI(
    api_key=OPENAI_API_KEY,
    base_url="https://openai.api.proxyapi.ru/v1",
)

# Инициализируем Telegram бота
bot = telebot.TeleBot(TELEGRAM_BOT_TOKEN)

def get_chatgpt_response(user_message: str) -> str:
    """
    Отправляет сообщение пользователя в OpenAI ChatGPT и возвращает ответ
    
    Args:
        user_message (str): Сообщение от пользователя
        
    Returns:
        str: Ответ от ChatGPT
    """
    try:
        # Системное сообщение для задания роли боту
        system_message = "Ты вежливый и профессиональный личный помощник, работающий в Telegram."
        
        # Создаем запрос к ChatGPT
        chat_completion = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {
                    "role": "system",
                    "content": system_message
                },
                {
                    "role": "user",
                    "content": user_message
                }
            ]
        )
        
        # Получаем ответ
        response = chat_completion.choices[0].message.content
        return response
        
    except Exception as e:
        logger.error(f"Ошибка при обращении к OpenAI: {e}")
        return "Извините, произошла ошибка при обработке вашего запроса. Попробуйте позже."

@bot.message_handler(commands=['start'])
def send_welcome(message):
    """Обработчик команды /start"""
    welcome_text = (
        "👋 Здравствуйте! Я ваш персональный помощник-секретарь.\n\n"
        "Просто напишите мне сообщение, и я постараюсь помочь вам.\n"
        "Я вежливый и профессиональный, готов ответить на любые ваши вопросы!"
    )
    bot.reply_to(message, welcome_text)

@bot.message_handler(commands=['help'])
def send_help(message):
    """Обработчик команды /help"""
    help_text = (
        "🤖 Как я могу помочь:\n\n"
        "• Просто напишите мне любое сообщение\n"
        "• Я отвечу вежливо и профессионально\n"
        "• Использую ChatGPT для генерации ответов\n\n"
        "Команды:\n"
        "/start - приветствие\n"
        "/help - эта справка"
    )
    bot.reply_to(message, help_text)

@bot.message_handler(func=lambda message: True)
def handle_text_message(message):
    """Обработчик всех текстовых сообщений"""
    try:
        # Показываем, что бот печатает
        bot.send_chat_action(message.chat.id, 'typing')
        
        # Получаем ответ от ChatGPT
        response = get_chatgpt_response(message.text)
        
        # Отправляем ответ пользователю
        bot.reply_to(message, response)
        
        logger.info(f"Обработано сообщение от пользователя {message.from_user.id}")
        
    except Exception as e:
        logger.error(f"Ошибка при обработке сообщения: {e}")
        bot.reply_to(message, "Произошла ошибка при обработке вашего сообщения. Попробуйте позже.")


def main():
    """Основная функция запуска бота"""
    logger.info("Запуск Telegram-бота...")
    
    try:
        # Запускаем бота
        logger.info("Бот запущен и ожидает сообщения...")
        bot.polling(none_stop=True, interval=0)
        
    except KeyboardInterrupt:
        logger.info("Бот остановлен пользователем")
    except Exception as e:
        logger.error(f"Ошибка при запуске бота: {e}")

if __name__ == "__main__":
    main()
