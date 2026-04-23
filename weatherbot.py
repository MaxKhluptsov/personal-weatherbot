import feedparser
import requests
import os
import re

# --- НАСТРОЙКИ (теперь читаются из переменных окружения) ---
RSS_URL = 'https://meteoinfo.ru/rss/forecasts/index.php?s=29637'  # Ваш правильный URL
# Токен и ID теперь берутся из секретов GitHub
BOT_TOKEN = os.environ.get('BOT_TOKEN')
CHAT_ID = os.environ.get('CHAT_ID')
# ---------------------------------------------------------

def clean_text(text):
    """Убирает лишние пробелы и переносы строк"""
    if not text:
        return ''
    # Заменяем переносы строк и множественные пробелы на один пробел
    text = re.sub(r'\s+', ' ', text)
    return text.strip()

def get_weather_forecast():
    """Получает прогноз из RSS и возвращает красивое сообщение"""
    if not BOT_TOKEN or not CHAT_ID:
        print("Ошибка: не заданы BOT_TOKEN или CHAT_ID")
        return None

    try:
        feed = feedparser.parse(RSS_URL)
        if feed.bozo:
            print(f"Предупреждение при парсинге RSS: {feed.bozo_exception}")

        if not feed.entries:
            print("В RSS-ленте нет записей")
            return None

        # Формируем сообщение
        message_lines = ["🌤 *Прогноз погоды в Новосибирске*\\\n"]

        # Обрабатываем первые 3-4 дня прогноза
        for entry in feed.entries[:4]:
            # Извлекаем заголовок, который обычно имеет вид "Новосибирск, 23 апреля"
            title = clean_text(entry.title)
            # Извлекаем описание прогноза
            description = clean_text(entry.description)

            # Добавляем дату (отделяем её от города)
            if ',' in title:
                city, date = title.split(',', 1)
                message_lines.append(f"*{date.strip()}*:")
            else:
                message_lines.append(f"*{title}*:")

            # Добавляем описание погоды
            message_lines.append(f"{description}\\\n")

        return "\n".join(message_lines)

    except Exception as e:
        print(f"Ошибка при получении RSS: {e}")
        return None

def send_telegram_message(message_text):
    """Отправляет сообщение в Telegram"""
    url = f'https://api.telegram.org/bot{BOT_TOKEN}/sendMessage'
    payload = {
        'chat_id': CHAT_ID,
        'text': message_text,
        'parse_mode': 'MarkdownV2',  # Используем MarkdownV2 для надежного экранирования
        'disable_web_page_preview': True
    }
    try:
        response = requests.post(url, json=payload, timeout=10)
        response.raise_for_status()
        print("Сообщение успешно отправлено.")
        return True
    except Exception as e:
        print(f"Ошибка отправки в Telegram: {e}")
        if response:
            print(f"Ответ Telegram: {response.text}")
        return False

if __name__ == "__main__":
    print("Запуск скрипта получения погоды...")
    forecast = get_weather_forecast()
    if forecast:
        print("Прогноз получен, отправляем в Telegram...")
        send_telegram_message(forecast)
    else:
        print("Не удалось получить прогноз.")
        # Можно отправить сообщение об ошибке
        if BOT_TOKEN and CHAT_ID:
            send_telegram_message("⚠️ Не удалось получить прогноз погоды с сайта метеоинфо.")
