# 🪷 mizhnami — простір довіри

> **Індивідуальний простір психологічної підтримки та тілесної усвідомленості**  
> 🌐 Сайт: **[mizhnami.space](https://mizhnami.space)** · 📍 Онлайн та в Одесі

![Django](https://img.shields.io/badge/Django-6.1-1F351D?style=flat-square&logo=django&logoColor=white)
![Python](https://img.shields.io/badge/Python-3.12+-4A6741?style=flat-square&logo=python&logoColor=white)
![Vercel](https://img.shields.io/badge/Deploy-Vercel%20Serverless-000000?style=flat-square&logo=vercel&logoColor=white)
![WhiteNoise](https://img.shields.io/badge/Static-WhiteNoise-8FA987?style=flat-square)
![Telegram](https://img.shields.io/badge/Notifications-Telegram%20Bot%20API-229ED9?style=flat-square&logo=telegram&logoColor=white)
![Tests](https://img.shields.io/badge/Tests-21%20passing-4A6741?style=flat-square)

---

## 🧭 Швидка навігація

- [✨ Стек та ключові можливості](#-стек-та-ключові-можливості)
- [🏗️ Як влаштований Django у цьому проєкті](#️-як-влаштований-django-у-цьому-проєкті)
- [🛡️ Антиспам-захист форми запису](#️-антиспам-захист-форми-запису)
- [💻 Локальна розробка](#-локальна-розробка)
- [🚀 Покроковий деплой (GitHub → Vercel)](#-покроковий-деплой-github--vercel)
- [🔐 Змінні середовища на Vercel](#-змінні-середовища-на-vercel)
- [🛠️ Часті питання та вирішення проблем](#️-часті-питання-та-вирішення-проблем)

---

## ✨ Стек та ключові можливості

- 🐍 **Backend:** Django 6.1 (*stateless*, без бази даних — повністю готовий до serverless-деплою на Vercel)
- 🎨 **Frontend:** Django Templates (HTML), скомпільований Tailwind CSS + кастомний `modern.css` (*Liquid Glass*, плавні GPU-анімації, ботанічний фон на Canvas), Vanilla JS
- 📦 **Статика в продакшені:** `WhiteNoise` поверх директорії `staticfiles/`
- 📨 **Заявки:** пряма синхронна доставка у **Telegram Bot API** + кнопки **Telegram / WhatsApp** із предзаповненим привітанням
- 🛡️ **Захист від спам-ботів:** 4-рівневий невидимий фільтр без капчі
- 🔍 **SEO та соцмережі:** фірмова OG-обкладинка `1200×630`, повний набір favicon (`SVG`, `PNG`, `ICO`, `Apple Touch`), `JSON-LD` (`ProfessionalService` + `FAQPage`), `/robots.txt` та `/sitemap.xml`
- 📊 **Аналітика:** Vercel Web Analytics + кастомні події конверсії (`open_booking`, `booking_sent`, `click_telegram`, `click_whatsapp`)

---

## 🏗️ Як влаштований Django у цьому проєкті

Проєкт навмисно працює **без бази даних** (`DATABASES = {}` у `config/settings.py`). Увесь контент зберігається у структурованому коді, а заявки напряму летять у Telegram — це робить сайт легким, надійним і повністю сумісним із serverless-функціями Vercel.

### 📁 Структура проєкту

```text
Sophia/
├── config/                     # ⚙️ Конфігурація Django-проєкту
│   ├── settings.py             # Налаштування, читання .env, ALLOWED_HOSTS, CSRF, посилання месенджерів
│   ├── urls.py                 # Кореневий роутер — перенаправляє все у main/urls.py
│   └── wsgi.py                 # Точка входу для Vercel (огортає Django у WhiteNoise)
├── main/                       # 🌿 Основний застосунок сайту
│   ├── content.py              # Тексти станів, тем розмов, FAQ та SVG-іконки
│   ├── views.py                # Контролери: index, booking_create, robots_txt, sitemap_xml
│   ├── forms.py                # Валідація форми, підписаний тайм-токен та контентний антиспам
│   ├── notifications.py        # Синхронна відправка заявок у Telegram Bot API
│   ├── urls.py                 # Маршрути: /, /booking/, /robots.txt, /sitemap.xml, /favicon.ico
│   ├── tests.py                # 21 автотест (сторінка, форма, антиспам, Telegram API, SEO)
│   ├── management/commands/
│   │   └── test_telegram.py    # Команда перевірки підключення Telegram-бота
│   ├── templates/main/
│   │   └── index.html          # Головний шаблон + JSON-LD + вбудований JS
│   └── static/main/            # 🎨 Вихідні статичні файли (редагуємо ЛИШЕ тут)
│       ├── css/tailwind.css    # Скомпільовані утиліти Tailwind
│       ├── css/modern.css      # Кастомні стилі, Liquid Glass, адаптивність та анімації
│       ├── img/                # OG-обкладинка, favicon-набір, постер відео
│       └── video/              # Безшовна відео-анімація блоку «мій шлях» (MP4 / WebM)
├── staticfiles/                # 📦 Зібрана статика для Vercel (генерується через collectstatic)
├── vercel.json                 # ☁️ Маршрутизація Vercel → config/wsgi.py (з пропуском /_vercel/*)
├── requirements.txt            # 📋 Python-залежності
├── .env.example                # 📝 Шаблон змінних середовища
└── .env                        # 🔐 Локальні секрети (у git НЕ потрапляє)
```

### 🔄 Як проходить запит

1. **📄 Відкриття сайту (`GET /`):**
   - `vercel.json` передає запит у `config/wsgi.py` (`app`), але пропускає `/_vercel/*` напряму для Vercel Web Analytics.
   - Усі файли `/static/...` миттєво віддає `WhiteNoise` із папки `staticfiles/` (минаючи Django).
   - Для `/` спрацьовує `main/views.py → index()`: завантажує дані з `main/content.py`, генерує підписаний `form_token`, додає м’яке привітання `?text=...` до посилань месенджерів і рендерить `index.html`.

2. **✉️ Надсилання заявки (`POST /booking/`):**
   - JS на сторінці валідує поля та надсилає AJAX `POST` із `CSRF`-токеном у `main/views.py → booking_create()`.
   - Бекенд перевіряє 4 рівні антиспаму та `BookingForm` (`main/forms.py`).
   - Якщо дані коректні — `main/notifications.py → notify_booking()` надсилає повідомлення в Telegram і повертає `200 {"ok": true}` (або `502` у разі помилки доставки).

### 📦 Статика: `main/static/` проти `staticfiles/`

> [!IMPORTANT]
> - 💻 **Локально (`DJANGO_DEBUG=1`):** Django сам віддає файли з `main/static/`.
> - ☁️ **На Vercel (`DJANGO_DEBUG=0`):** `WhiteNoise` у `config/wsgi.py` читає файли **лише з `staticfiles/`**.
> - Після будь-яких правок CSS, зображень або відео **обов’язково** виконуйте `collectstatic` і комітьте обидві папки.
> - Щоб скинути кеш браузера після змін у `modern.css`, збільшуйте версію `?v=...` у `main/templates/main/index.html`.

---

## 🛡️ Антиспам-захист форми запису

Форма захищена від автоматичних SEO- та спам-ботів без нав’язливих капч (`main/forms.py`, `main/views.py`):

1. **⏱️ Підписаний тайм-токен (`form_token`)** — бекенд підписує час відкриття сторінки через `django.core.signing.Signer`. Заявки, відправлені напряму без сторінки або швидше ніж за **2 секунди**, відкидаються.
2. **🖱️ Підтвердження JS-взаємодії (`js_ok`)** — поле заповнюється лише під час реального відкриття модального вікна користувачем.
3. **🔎 Контентний фільтр (`is_spam_content`)** — блокує URL/домени та типові рекламні SEO-фрази в імені чи темі *(при цьому посилання на кшталт `https://t.me/username` у полі контакту дозволені)*.
4. **🍯 Прихована off-screen приманка (`website`)** — невидиме для людини поле для автоматичних ботів.

При спрацюванні будь-якого рівня бот отримує фейковий `200 {"ok": true}`, а **в Telegram нічого не надсилається**.

---

## 💻 Локальна розробка

### 1️⃣ Первинне налаштування

```bash
# Створити та активувати віртуальне середовище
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

> [!TIP]
> `config/settings.py` читає `.env` один раз під час запуску. Після редагування `.env` **перезапустіть** `runserver`.

### 2️⃣ Щоденні команди

```bash
# ▶️ Запустити локальний сервер
DJANGO_DEBUG=1 .venv/bin/python manage.py runserver 127.0.0.1:8001

# ✅ Прогнати всі автотести (очікувано: Ran 21 tests ... OK)
.venv/bin/python manage.py test

# 📨 Перевірити доставку в Telegram
.venv/bin/python manage.py test_telegram

# 📦 Оновити staticfiles/ після правок у main/static/
.venv/bin/python manage.py collectstatic --noinput
```

### ✏️ Де що редагувати

| Завдання | Файл |
| :--- | :--- |
| 📝 Тексти станів, тем розмов, FAQ та SVG-іконки | `main/content.py` |
| 🧩 Розмітка, секції, JSON-LD, JS-анімації, форма | `main/templates/main/index.html` |
| 🎨 Стилі, палітра, адаптивність та ефекти | `main/static/main/css/modern.css` |
| 🛡️ Валідація форми й правила антиспаму | `main/forms.py` + `main/views.py` |

*(Якщо додали нові Tailwind-класи, яких ще немає в `tailwind.css` — перезберіть через `npx tailwindcss@3 -c tailwind.config.js -i tailwind/input.css -o main/static/main/css/tailwind.css --minify` та виконайте `collectstatic`.)*

---

## 🚀 Покроковий деплой (GitHub → Vercel)

Проєкт підключений до Vercel через GitHub: **кожен `git push` у гілку `main` автоматично запускає збірку та публікацію на [mizhnami.space](https://mizhnami.space)**.

1. **👀 Перевірте локально**
   ```bash
   DJANGO_DEBUG=1 .venv/bin/python manage.py runserver 127.0.0.1:8001
   ```
   Перевірте десктоп та мобільний вигляд на `http://127.0.0.1:8001/`.

2. **📦 Оновіть версію CSS і зберіть статику** *(якщо змінювали `main/static/`)*
   - Збільште `?v=...` біля `modern.css` у `main/templates/main/index.html`.
   - Запустіть:
     ```bash
     .venv/bin/python manage.py collectstatic --noinput
     ```

3. **🧪 Проженіть автотести**
   ```bash
   .venv/bin/python manage.py test
   ```

4. **📤 Закомітьте й відправте в GitHub**
   ```bash
   git status -s            # переконайтесь, що .env НЕ в списку
   git add main/ staticfiles/
   git commit -m "короткий опис змін"
   git push origin main
   ```

5. **⏱️ Дочекайтесь автодеплою**
   - За **30–60 секунд** у панелі **Vercel → `mizhnami` → Deployments** з’явиться статус **Ready**.
   - Оновіть **mizhnami.space** (`Cmd + Shift + R` за потреби).

---

## 🔐 Змінні середовища на Vercel

Локальний файл `.env` не відправляється в GitHub. Для продакшену задайте змінні в **Vercel → Project Settings → Environment Variables**:

| Змінна | Обов’язкова | Опис |
| :--- | :---: | :--- |
| `DJANGO_SECRET_KEY` | ✅ | Довгий випадковий ключ (без нього Django у `DEBUG=0` не запуститься) |
| `DJANGO_DEBUG` | ➖ | У продакшені має бути `0` (або не задано) |
| `TELEGRAM_BOT_TOKEN` | ✅ | Токен бота від `@BotFather` |
| `TELEGRAM_CHAT_ID` | ✅ | ID чату або користувача для отримання заявок |
| `TELEGRAM_DIRECT_URL` | ⭐ | Пряме посилання на Telegram (`https://t.me/...`) |
| `WHATSAPP_DIRECT_URL` | ⭐ | Пряме посилання на WhatsApp (`https://wa.me/380...`) |

> [!NOTE]
> Після зміни будь-якої змінної у Vercel натисніть **Deployments → ⋯ → Redeploy**, щоб оновлена конфігурація застосувалась.  
> Щоб активувати статистику відвідувань і кліків, увімкніть **Vercel → Analytics → Enable**.

---

## 🛠️ Часті питання та вирішення проблем

- **🎨 На локалці стилі оновилися, а на `mizhnami.space` — старі:**  
  Забули виконати `.venv/bin/python manage.py collectstatic --noinput`, закомітити `staticfiles/` або підняти `?v=...` в `index.html`.
- **🔗 На сайті відкриваються старі посилання Telegram / WhatsApp:**  
  Оновіть `TELEGRAM_DIRECT_URL` / `WHATSAPP_DIRECT_URL` у змінних Vercel та зробіть **Redeploy**.
- **🖼️ У Telegram показується старе превью сайту:**  
  Telegram кешує OG-обкладинки — надішліть `https://mizhnami.space` офіційному боту `@WebpageBot`, щоб миттєво оновити кеш.
- **❌ Форма повертає помилку `502`:**  
  Перевірте `TELEGRAM_BOT_TOKEN` і `TELEGRAM_CHAT_ID` у Vercel та переконайтеся, що ви натиснули `/start` у своєму боті.
- **🔒 Локально редиректить на HTTPS або просить `DJANGO_SECRET_KEY`:**  
  Запускайте сервер із префіксом `DJANGO_DEBUG=1 .venv/bin/python manage.py runserver 127.0.0.1:8001`.
