# mizhnami — простір довіри

Сайт психологічної підтримки та тілесної усвідомленості.

## Стек технологій
- **Backend:** Django 6.1 (без збереження в БД, повністю serverless-ready)
- **Frontend:** Vanilla HTML, CSS (Tailwind CSS, Glassmorphism, 3D soft shadows)
- **Сповіщення:** Telegram Bot API (пряма синхронна доставка заявок)
- **Деплой:** Vercel (`WhiteNoise` поверх `staticfiles/`)

## Локальний запуск

```bash
# 1. Встановити залежності
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# 2. Налаштувати змінні середовища
cp .env.example .env
# Заповніть TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID, а також за потреби TELEGRAM_DIRECT_URL і WHATSAPP_DIRECT_URL у .env

# 3. Перевірити роботу Telegram
python manage.py test_telegram

# 4. Запустити тести
python manage.py test

# 5. Запустити dev-сервер
DJANGO_DEBUG=1 python manage.py runserver
```

## Збірка стилів

Якщо ви додали або змінили класи Tailwind у `main/templates/main/index.html`, перезберіть CSS і оновіть `staticfiles/` перед комітом:

```bash
npx tailwindcss@3 -c tailwind.config.js -i tailwind/input.css -o main/static/main/css/tailwind.css --minify
python manage.py collectstatic --noinput
```

## Контент сайту
Тексти тем розмов, описів та станів цілісності зберігаються у файлі `main/content.py`. Щоб змінити будь-який текст — відредагуйте цей файл і закомітьте в git.
