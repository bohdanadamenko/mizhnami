# 🪷 mizhnami — простір довіри

> **Психологічна підтримка та тілесна усвідомленість** · **Psychological Support & Somatic Awareness**  
> 🌐 Production: **[mizhnami.space](https://mizhnami.space)**

![Django](https://img.shields.io/badge/Django-6.1-1F351D?style=flat-square&logo=django&logoColor=white)
![Python](https://img.shields.io/badge/Python-3.12+-4A6741?style=flat-square&logo=python&logoColor=white)
![Vercel](https://img.shields.io/badge/Deploy-Vercel%20Serverless-000000?style=flat-square&logo=vercel&logoColor=white)
![WhiteNoise](https://img.shields.io/badge/Static-WhiteNoise-8FA987?style=flat-square)
![Telegram](https://img.shields.io/badge/Notifications-Telegram%20Bot%20API-229ED9?style=flat-square&logo=telegram&logoColor=white)

**Мова / Language:** [🇺🇦 Українська](#-українська-версія) · [🇬🇧 English](#-english-version)

---

## 🇺🇦 Українська версія

### ✨ Стек технологій

- 🐍 **Backend:** Django 6.1 (повністю *stateless* — без бази даних, готовий до serverless-деплою на Vercel)
- 🎨 **Frontend:** Django Templates (HTML), Tailwind CSS + кастомний `modern.css` (Liquid Glass, плавні анімації), Vanilla JS
- 📦 **Статика у продакшені:** `WhiteNoise` поверх директорії `staticfiles/`
- 📨 **Сповіщення про заявки:** Telegram Bot API (синхронна пряма доставка з бекенду)
- 🚀 **Хостинг і автодеплой:** Vercel (`@vercel/python` + `config/wsgi.py`)

---

### 🏗️ Як влаштований і працює Django у цьому проєкті

Проєкт навмисно побудований **без бази даних** (`DATABASES = {}` у `config/settings.py`). Це дає змогу запускати сайт на serverless-функціях Vercel без зовнішньої БД та міграцій.

#### 📁 Структура проєкту

```text
Sophia/
├── config/                     # ⚙️ Конфігурація Django-проєкту
│   ├── settings.py             # Налаштування, читання .env, ALLOWED_HOSTS, CSRF, посилання месенджерів
│   ├── urls.py                 # Кореневий роутер — перенаправляє все у main/urls.py
│   └── wsgi.py                 # Точка входу для Vercel (огортає Django у WhiteNoise)
├── main/                       # 🌿 Основний застосунок сайту
│   ├── content.py              # Тексти й SVG-іконки (блоки «цілісність» та «теми розмов»)
│   ├── views.py                # Контролери: index (GET /) та booking_create (POST /booking/)
│   ├── forms.py                # Валідація форми запису + захист від спам-ботів (honeypot)
│   ├── notifications.py        # Відправка заявок у Telegram Bot API
│   ├── urls.py                 # Маршрути застосунку (/ та /booking/)
│   ├── tests.py                # Автотести (15 тестів: сторінка, форма, Telegram API, контент)
│   ├── management/commands/
│   │   └── test_telegram.py    # Команда перевірки підключення Telegram-бота
│   ├── templates/main/
│   │   └── index.html          # Головний шаблон сторінки + вбудований JS
│   └── static/main/            # 🎨 Вихідні статичні файли (редагуємо ЛИШЕ тут)
│       ├── css/tailwind.css    # Скомпільовані утиліти Tailwind
│       ├── css/modern.css      # Усі кастомні стилі, анімації та адаптивність
│       ├── img/                # Постер та зображення
│       └── video/              # Відео-анімація блоку «мій шлях» (MP4 / WebM)
├── staticfiles/                # 📦 Зібрана статика (створюється командою collectstatic для Vercel)
├── vercel.json                 # ☁️ Конфігурація маршрутизації Vercel → config/wsgi.py
├── requirements.txt            # 📋 Python-залежності
├── .env.example                # 📝 Шаблон змінних середовища
└── .env                        # 🔐 Локальні секрети та посилання (у git НЕ потрапляє)
```

#### 🔄 Життєвий цикл запитів

1. **Відкриття сайту (`GET /`):**
   - `vercel.json` спрямовує будь-який запит у `config/wsgi.py` (`app`).
   - Якщо шлях починається з `/static/...`, `WhiteNoise` миттєво віддає файл напряму з папки `staticfiles/` (минаючи Django).
   - Для `/` запит потрапляє в `main/views.py → index()`: Django бере тексти з `main/content.py` (`get_states()`, `get_topics()`) і посилання `TELEGRAM_DIRECT_URL` / `WHATSAPP_DIRECT_URL` із `settings.py`, рендерить `main/templates/main/index.html` та повертає HTML.

2. **Надсилання заявки (`POST /booking/`):**
   - JS на сторінці перевіряє поля та надсилає AJAX `POST` із `CSRF`-токеном у `main/views.py → booking_create()`.
   - `BookingForm` (`main/forms.py`) валідує `name`, `contact`, `topic` і приховане поле-пастку `website` (якщо його заповнив спам-бот — повертається фейковий успіх, у Telegram нічого не йде).
   - Якщо є помилки — повертається JSON `400` із теплими повідомленнями українською.
   - Якщо все коректно — `main/notifications.py → notify_booking()` синхронно надсилає повідомлення в Telegram Bot API і повертає `200 {"ok": true}` (або `502` у разі помилки доставки).

#### 📦 Як працює статика (`main/static/` vs `staticfiles/`)

- 💻 **Локально (`DJANGO_DEBUG=1`):** dev-сервер Django віддає файли напряму з `main/static/`.
- ☁️ **На Vercel (`DJANGO_DEBUG=0`):** Django не роздає статику сам — це робить `WhiteNoise` у `config/wsgi.py`, читаючи файли **виключно з папки `staticfiles/`**.
- ⚠️ Тому після будь-яких правок у `main/static/` (CSS, зображення, відео) **обов’язково** запускайте `collectstatic` і комітьте обидві папки.
- 🧹 Браузери кешують CSS. Щоб користувачі одразу отримали нові стилі, збільшуйте номер версії `?v=...` у `main/templates/main/index.html` після кожної правки `modern.css`.

---

### 💻 Локальна розробка

#### 1️⃣ Первинне налаштування

```bash
# Створити й активувати віртуальне середовище
python3 -m venv .venv
source .venv/bin/activate

# Встановити залежності
pip install -r requirements.txt

# Створити .env із шаблону
cp .env.example .env
```

Заповніть `.env`:
```env
DJANGO_DEBUG=1
DJANGO_SECRET_KEY=будь-який-довгий-випадковий-ключ
TELEGRAM_BOT_TOKEN=123456:ABC...
TELEGRAM_CHAT_ID=123456789
TELEGRAM_DIRECT_URL=https://t.me/ваш_нік
WHATSAPP_DIRECT_URL=https://wa.me/380XXXXXXXXX
```

> 💡 **Зверніть увагу:** `config/settings.py` зчитує `.env` один раз під час старту сервера. Після редагування `.env` **перезапустіть** `runserver`.

#### 2️⃣ Щоденні команди

```bash
# ▶️ Запустити локальний сервер (DJANGO_DEBUG=1 перекриває DEBUG=0 із .env)
DJANGO_DEBUG=1 .venv/bin/python manage.py runserver 127.0.0.1:8001

# ✅ Прогнати автотести (має бути: Ran 15 tests ... OK)
.venv/bin/python manage.py test

# 📨 Перевірити підключення Telegram-бота
.venv/bin/python manage.py test_telegram

# 📦 Оновити staticfiles/ після правок у main/static/
.venv/bin/python manage.py collectstatic --noinput
```

#### ✏️ Де що редагувати

| Що змінюємо | Файл |
| :--- | :--- |
| 📝 Тексти станів, тем розмов та SVG-іконки | `main/content.py` |
| 🧩 Розмітка, секції, JS-анімації, форма | `main/templates/main/index.html` |
| 🎨 Стилі, кольори, адаптивність, ефекти | `main/static/main/css/modern.css` |
| 🛡️ Валідація форми та тексти помилок | `main/forms.py` + `validateClientForm()` в `index.html` |

*(Якщо додали нові утиліти Tailwind, яких ще немає в `tailwind.css` — перезберіть їх через `npx tailwindcss@3 -c tailwind.config.js -i tailwind/input.css -o main/static/main/css/tailwind.css --minify` і виконайте `collectstatic`.)*

---

### 🚀 Покрокова інструкція з деплою (GitHub → Vercel)

Проєкт підключено до Vercel через GitHub: **кожен `git push` у гілку `main` автоматично запускає збірку та публікацію на [mizhnami.space](https://mizhnami.space)**.

1. **👀 Перевірте локально**
   ```bash
   DJANGO_DEBUG=1 .venv/bin/python manage.py runserver 127.0.0.1:8001
   ```
   Відкрийте `http://127.0.0.1:8001/` та перевірте ПК і мобільну версію.

2. **📦 Оновіть версію CSS і зберіть статику** *(якщо змінювали файли в `main/static/`)*
   - Збільште `?v=...` біля `modern.css` у `main/templates/main/index.html` (наприклад, `?v=61` → `?v=62`).
   - Виконайте:
     ```bash
     .venv/bin/python manage.py collectstatic --noinput
     ```

3. **🧪 Проженіть автотести**
   ```bash
   .venv/bin/python manage.py test
   ```

4. **📤 Закомітьте й відправте у GitHub**
   ```bash
   git status -s          # переконайтесь, що .env НЕ в списку
   git add main/ staticfiles/
   git commit -m "короткий опис змін"
   git push origin main
   ```

5. **⏱️ Дочекайтесь автодеплою на Vercel**
   - За **30–60 секунд** у панелі **Vercel → `mizhnami` → Deployments** з’явиться статус **Ready**.
   - Оновіть **mizhnami.space** (`Cmd + Shift + R` за потреби).

#### 🔐 Змінні середовища на Vercel

Локальний `.env` не пушиться в GitHub. Для продакшену задайте змінні в **Vercel → Project Settings → Environment Variables**:

| Змінна | Обов’язкова | Опис |
| :--- | :---: | :--- |
| `DJANGO_SECRET_KEY` | ✅ | Довгий випадковий ключ (без нього Django в `DEBUG=0` не стартує) |
| `DJANGO_DEBUG` | ➖ | У продакшені має бути `0` (або не задано) |
| `TELEGRAM_BOT_TOKEN` | ✅ | Токен бота від `@BotFather` |
| `TELEGRAM_CHAT_ID` | ✅ | ID чату / акаунта для отримання заявок |
| `TELEGRAM_DIRECT_URL` | ⭐ | Пряме посилання на Telegram (`https://t.me/...`) |
| `WHATSAPP_DIRECT_URL` | ⭐ | Пряме посилання на WhatsApp (`https://wa.me/380...`) |

> 🔁 **Важливо:** після зміни будь-якої змінної у Vercel натисніть **Deployments → ⋯ → Redeploy**, щоб нова конфігурація застосувалась.

#### 🛠️ Часті проблеми та рішення

- **🎨 На локалці стилі оновилися, а на `mizhnami.space` — старі:** забули виконати `collectstatic`, закомітити `staticfiles/` або підняти `?v=...` в `index.html`.
- **🔗 На сайті старі посилання Telegram / WhatsApp:** оновіть `TELEGRAM_DIRECT_URL` / `WHATSAPP_DIRECT_URL` у змінних Vercel і зробіть **Redeploy**.
- **❌ Форма повертає `502`:** перевірте `TELEGRAM_BOT_TOKEN` і `TELEGRAM_CHAT_ID` у Vercel та переконайтесь, що ви натиснули `/start` у своєму боті.
- **🔒 Локально редиректить на HTTPS або просить `DJANGO_SECRET_KEY`:** запускайте з префіксом `DJANGO_DEBUG=1`.

---

## 🇬🇧 English Version

### ✨ Tech Stack

- 🐍 **Backend:** Django 6.1 (fully *stateless* — no database required, serverless-ready on Vercel)
- 🎨 **Frontend:** Django Templates (HTML), Tailwind CSS + custom `modern.css` (Liquid Glass aesthetic, GPU animations), Vanilla JS
- 📦 **Production Static Files:** `WhiteNoise` serving from `staticfiles/`
- 📨 **Booking Notifications:** Telegram Bot API (direct synchronous delivery)
- 🚀 **Hosting & CI/CD:** Vercel (`@vercel/python` + `config/wsgi.py`)

---

### 🏗️ How Django Works in This Project

This project intentionally runs **without a database** (`DATABASES = {}` in `config/settings.py`), making it lightweight, zero-maintenance, and natively compatible with Vercel Serverless Functions.

#### 📁 Project Structure

```text
Sophia/
├── config/                     # ⚙️ Django project configuration
│   ├── settings.py             # Settings, .env loader, ALLOWED_HOSTS, CSRF, messenger URLs
│   ├── urls.py                 # Root URL router → delegates to main/urls.py
│   └── wsgi.py                 # Vercel entrypoint (wraps Django app with WhiteNoise)
├── main/                       # 🌿 Main application
│   ├── content.py              # Copy & SVG icons ("states" and "conversation topics")
│   ├── views.py                # Views: index (GET /) and booking_create (POST /booking/)
│   ├── forms.py                # Booking form validation + anti-spam honeypot field
│   ├── notifications.py        # Sends booking payloads to Telegram Bot API
│   ├── urls.py                 # App routes (/ and /booking/)
│   ├── tests.py                # Automated test suite (15 tests)
│   ├── management/commands/
│   │   └── test_telegram.py    # CLI check for Telegram Bot connectivity
│   ├── templates/main/
│   │   └── index.html          # Main landing page template + inline JS
│   └── static/main/            # 🎨 Source static assets (edit ONLY here)
│       ├── css/tailwind.css    # Compiled Tailwind utility classes
│       ├── css/modern.css      # Custom styles, Liquid Glass theme & animations
│       ├── img/                # Video poster & images
│       └── video/              # Seamless looping MP4 / WebM animation
├── staticfiles/                # 📦 Collected static assets (generated via collectstatic for Vercel)
├── vercel.json                 # ☁️ Vercel routing config → config/wsgi.py
├── requirements.txt            # 📋 Python dependencies
├── .env.example                # 📝 Environment variables template
└── .env                        # 🔐 Local secrets & links (gitignored)
```

#### 🔄 Request Lifecycle

1. **Page Load (`GET /`):**
   - `vercel.json` routes all requests to `config/wsgi.py` (`app`).
   - Requests under `/static/...` are served directly from `staticfiles/` by `WhiteNoise`.
   - Requests to `/` hit `main/views.py → index()`, which loads structured content from `main/content.py` and messenger URLs from `settings.py`, then renders `main/templates/main/index.html`.

2. **Booking Submission (`POST /booking/`):**
   - Client-side JS validates fields and sends an AJAX `POST` request with a `CSRF` token to `main/views.py → booking_create()`.
   - `BookingForm` (`main/forms.py`) validates `name`, `contact`, `topic`, and the hidden `website` honeypot (bots get a silent `200 {"ok": true}` without triggering Telegram).
   - Invalid submissions return `400` JSON with friendly Ukrainian error messages.
   - Valid submissions synchronously notify Telegram via `main/notifications.py → notify_booking()` and return `200 {"ok": true}` (or `502` on delivery failure).

#### 📦 Static Assets (`main/static/` vs `staticfiles/`)

- 💻 **Locally (`DJANGO_DEBUG=1`):** Django's dev server serves directly from `main/static/`.
- ☁️ **On Vercel (`DJANGO_DEBUG=0`):** `WhiteNoise` in `config/wsgi.py` serves strictly from `staticfiles/`.
- ⚠️ Always run `collectstatic` and commit `staticfiles/` after editing CSS, images, or video, and bump the `?v=...` cache-buster on `modern.css` in `index.html`.

---

### 💻 Local Development

```bash
# 1. Create & activate virtual environment
python3 -m venv .venv
source .venv/bin/activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Create .env from template and fill in your tokens/URLs
cp .env.example .env

# 4. Run tests (expected: Ran 15 tests ... OK)
.venv/bin/python manage.py test

# 5. Verify Telegram Bot setup
.venv/bin/python manage.py test_telegram

# 6. Start local dev server
DJANGO_DEBUG=1 .venv/bin/python manage.py runserver 127.0.0.1:8001
```

> 💡 **Note:** `.env` is read once on server startup — restart `runserver` after editing `.env`.

---

### 🚀 Step-by-Step Deploy Guide (GitHub → Vercel)

Vercel is connected to GitHub: **every `git push` to `main` automatically builds and deploys to [mizhnami.space](https://mizhnami.space)**.

1. **👀 Preview locally** at `http://127.0.0.1:8001/` (both desktop & mobile).
2. **📦 Bump CSS version & collect static files** *(whenever `main/static/` changed)*:
   - Increment `?v=...` on `modern.css` in `main/templates/main/index.html`.
   - Run:
     ```bash
     .venv/bin/python manage.py collectstatic --noinput
     ```
3. **🧪 Run the test suite**:
   ```bash
   .venv/bin/python manage.py test
   ```
4. **📤 Commit & push to `main`**:
   ```bash
   git status -s          # verify .env is NOT listed
   git add main/ staticfiles/
   git commit -m "brief description of changes"
   git push origin main
   ```
5. **⏱️ Verify live deployment**:
   - Wait **30–60 seconds** for **Ready** status in **Vercel → `mizhnami` → Deployments**, then refresh **mizhnami.space**.

#### 🔐 Production Environment Variables (Vercel)

Configure in **Vercel → Project Settings → Environment Variables** (local `.env` is never committed):

| Variable | Required | Description |
| :--- | :---: | :--- |
| `DJANGO_SECRET_KEY` | ✅ | Long random secret key (required when `DEBUG=0`) |
| `DJANGO_DEBUG` | ➖ | Keep `0` (or unset) in production |
| `TELEGRAM_BOT_TOKEN` | ✅ | Bot token from `@BotFather` |
| `TELEGRAM_CHAT_ID` | ✅ | Target chat / user ID for booking alerts |
| `TELEGRAM_DIRECT_URL` | ⭐ | Direct Telegram button link (`https://t.me/...`) |
| `WHATSAPP_DIRECT_URL` | ⭐ | Direct WhatsApp button link (`https://wa.me/380...`) |

> 🔁 **Important:** After editing environment variables in Vercel, trigger **Deployments → ⋯ → Redeploy** so the running build picks up the new values.

#### 🛠️ Troubleshooting

- **🎨 Changes show locally but not on `mizhnami.space`:** Run `.venv/bin/python manage.py collectstatic --noinput`, commit `staticfiles/`, and bump `?v=...` in `index.html`.
- **🔗 Old Telegram / WhatsApp links on prod:** Update `TELEGRAM_DIRECT_URL` / `WHATSAPP_DIRECT_URL` in Vercel Environment Variables and **Redeploy**.
- **❌ Booking form returns `502`:** Double-check `TELEGRAM_BOT_TOKEN` & `TELEGRAM_CHAT_ID` in Vercel and make sure you sent `/start` to your bot.
- **🔒 Local HTTPS redirect / missing `SECRET_KEY` error:** Run with `DJANGO_DEBUG=1 .venv/bin/python manage.py runserver 127.0.0.1:8001`.
