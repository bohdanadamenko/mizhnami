# mizhnami — простір довіри

Лендинг психологической поддержки и телесной осознанности (**mizhnami.space**).

---

## Стек технологий

- **Backend:** Django 6.1 (stateless — без базы данных, полностью готов к serverless-деплою на Vercel)
- **Frontend:** Django Templates (HTML), CSS (скомпилированный Tailwind CSS + кастомный `modern.css` в стиле Liquid Glass), Vanilla JS
- **Статика в продакшене:** `WhiteNoise` поверх директории `staticfiles/`
- **Уведомления о заявках:** Telegram Bot API (синхронная прямая отправка с бэкенда)
- **Хостинг и автодеплой:** Vercel (`@vercel/python` + `config/wsgi.py`)

---

## Как устроен и работает Django в этом проекте

Проект намеренно сделан **без базы данных** (`DATABASES = {}` в `config/settings.py`). Это позволяет запускать его на serverless-функциях Vercel без внешнего сервера БД и миграций.

### Структура проекта

```text
Sophia/
├── config/                     # Конфигурация Django-проекта
│   ├── settings.py             # Настройки, чтение .env, ALLOWED_HOSTS, CSRF, ссылки мессенджеров
│   ├── urls.py                 # Корневой роутер — перенаправляет всё в main/urls.py
│   └── wsgi.py                 # Точка входа для Vercel (оборачивает Django в WhiteNoise)
├── main/                       # Основное приложение сайта
│   ├── content.py              # Тексты и SVG-иконки (блоки «цілісність» и «теми розмов»)
│   ├── views.py                # Контроллеры: index (GET /) и booking_create (POST /booking/)
│   ├── forms.py                # Валидация формы записи + защита от спам-ботов (honeypot)
│   ├── notifications.py        # Отправка заявок в Telegram Bot API
│   ├── urls.py                 # Маршруты приложения (/ и /booking/)
│   ├── tests.py                # Автотесты (15 тестов: страницы, форма, Telegram API, контент)
│   ├── management/commands/
│   │   └── test_telegram.py    # Команда проверки подключения Telegram-бота
│   ├── templates/main/
│   │   └── index.html          # Главный шаблон страницы + встроенный JS
│   └── static/main/            # Исходные статические файлы (редактируем ТОЛЬКО здесь)
│       ├── css/tailwind.css    # Скомпилированные утилиты Tailwind
│       ├── css/modern.css      # Все кастомные стили, анимации и адаптивность
│       ├── img/                # Постер и изображения
│       └── video/              # Видео-анимация блока «мій шлях» (MP4 / WebM)
├── staticfiles/                # Собранная статика (создаётся командой collectstatic для Vercel)
├── vercel.json                 # Конфигурация маршрутизации Vercel → config/wsgi.py
├── requirements.txt            # Python-зависимости
├── .env.example                # Шаблон переменных окружения
└── .env                        # Локальные секреты и ссылки (в git НЕ попадает)
```

### Жизненный цикл запросов

1. **Открытие сайта (`GET /`):**
   - `vercel.json` направляет любой запрос в `config/wsgi.py` (`app`).
   - Если путь начинается с `/static/...`, `WhiteNoise` мгновенно отдаёт файл напрямую из папки `staticfiles/` (минуя Django).
   - Для `/` запрос попадает в `main/views.py → index()`: Django берёт данные из `main/content.py` (`get_states()`, `get_topics()`) и ссылки `TELEGRAM_DIRECT_URL` / `WHATSAPP_DIRECT_URL` из `settings.py`, рендерит `main/templates/main/index.html` и возвращает HTML.

2. **Отправка заявки (`POST /booking/`):**
   - JS на странице валидирует поля, затем отправляет AJAX `POST` с `CSRF`-токеном в `main/views.py → booking_create()`.
   - `BookingForm` (`main/forms.py`) проверяет поля `name`, `contact`, `topic` и скрытое поле-ловушку `website` (если его заполнил спам-бот — возвращается фейковый успех, в Telegram ничего не уходит).
   - Если данные невалидны — возвращается JSON `400` с понятными текстами ошибок на украинском.
   - Если всё верно — `main/notifications.py → notify_booking()` синхронно отправляет сообщение в Telegram Bot API и возвращает `200 {"ok": true}` (или `502`, если доставка не удалась).

### Как работает статика (`main/static/` vs `staticfiles/`)

- **Локально (`DJANGO_DEBUG=1`):** Django dev-сервер сам отдаёт файлы напрямую из `main/static/`.
- **На Vercel (`DJANGO_DEBUG=0`):** Django не раздаёт статику сам — этим занимается `WhiteNoise` в `config/wsgi.py`, который читает файлы **исключительно из папки `staticfiles/`**.
- Поэтому после любых правок в `main/static/` (CSS, картинки, видео) **обязательно** выполнять `collectstatic`, чтобы скопировать изменения в `staticfiles/`, и коммитить обе папки.
- Кроме того, браузеры агрессивно кэшируют CSS. Чтобы пользователи сразу получили новые стили, в `main/templates/main/index.html` у `modern.css` используется параметр версии `?v=...` — увеличивайте его число на `+1` после правок CSS.

---

## Локальная разработка и запуск

### Первичная настройка

```bash
# 1. Создать и активировать виртуальное окружение
python3 -m venv .venv
source .venv/bin/activate

# 2. Установить зависимости
pip install -r requirements.txt

# 3. Создать файл .env из шаблона
cp .env.example .env
```

Откройте `.env` и заполните переменные:
```env
DJANGO_DEBUG=1
DJANGO_SECRET_KEY=любая-длинная-случайная-строка
TELEGRAM_BOT_TOKEN=123456:ABC...
TELEGRAM_CHAT_ID=123456789
TELEGRAM_DIRECT_URL=https://t.me/ваш_ник
WHATSAPP_DIRECT_URL=https://wa.me/380XXXXXXXXX
```

> **Важно:** `config/settings.py` читает `.env` один раз при старте процесса. Если вы изменили `.env`, **перезапустите** `runserver`.

### Повседневные команды

```bash
# Запустить локальный сервер (DJANGO_DEBUG=1 нужен, если в .env стоит DJANGO_DEBUG=0)
DJANGO_DEBUG=1 .venv/bin/python manage.py runserver 127.0.0.1:8001

# Прогнать все автотесты (должно быть: Ran 15 tests ... OK)
.venv/bin/python manage.py test

# Проверить, что Telegram-бот настроен и может слать сообщения
.venv/bin/python manage.py test_telegram

# Пересобрать статику в staticfiles/ (после правок CSS / картинок / видео)
.venv/bin/python manage.py collectstatic --noinput
```

### Где что редактировать

- **Тексты карточек, состояний и SVG-иконки:** `main/content.py`
- **Разметка, тексты секций, JS-анимации и форма:** `main/templates/main/index.html`
- **Стили, цвета, адаптивность, анимации:** `main/static/main/css/modern.css`
- **Сообщения валидации формы:** `main/forms.py` и JS-функция `validateClientForm()` в `main/templates/main/index.html`
- **Tailwind CSS** (только если добавлены новые Tailwind-классы, которых ещё нет в `tailwind.css`):
  ```bash
  npx tailwindcss@3 -c tailwind.config.js -i tailwind/input.css -o main/static/main/css/tailwind.css --minify
  .venv/bin/python manage.py collectstatic --noinput
  ```

---

## Подробная инструкция по деплою (GitHub → Vercel)

Проект подключён к Vercel через GitHub: **каждый `git push` в ветку `main` автоматически запускает сборку и публикацию на `mizhnami.space`**.

### Шаг 1. Проверьте сайт локально

Запустите сервер и откройте http://127.0.0.1:8001/ (проверьте и десктоп, и мобильный вид в DevTools):
```bash
DJANGO_DEBUG=1 .venv/bin/python manage.py runserver 127.0.0.1:8001
```

### Шаг 2. Обновите кэш-бастер и соберите статику (если менялись файлы в `main/static/`)

1. Если правили `main/static/main/css/modern.css`, откройте `main/templates/main/index.html` и увеличьте номер версии в строке подключения стилей (например, `?v=59` → `?v=60`):
   ```html
   <link rel="stylesheet" href="{% static 'main/css/modern.css' %}?v=60">
   ```
2. Скопируйте обновлённую статику в `staticfiles/` (именно её раздаёт WhiteNoise на Vercel):
   ```bash
   .venv/bin/python manage.py collectstatic --noinput
   ```

### Шаг 3. Прогоните автотесты

Убедитесь, что все 15 тестов проходят без ошибок:
```bash
.venv/bin/python manage.py test
```
Ожидаемый результат в конце вывода: `Ran 15 tests in ...s` → `OK`.

### Шаг 4. Проверьте изменённые файлы и отправьте в GitHub

```bash
# Посмотреть, какие файлы изменены
git status -s
```
> Убедитесь, что `.env` **не** отображается в списке (он добавлен в `.gitignore` и никогда не должен попадать в репозиторий).

Закоммитьте изменения и запушьте в `main`:
```bash
git add main/ staticfiles/
git commit -m "краткое описание изменений"
git push origin main
```
*(Если редактировали также `README.md`, `config/settings.py` или `requirements.txt` — добавьте их в `git add` явно.)*

### Шаг 5. Дождитесь автодеплоя Vercel

1. После `git push origin main` Vercel автоматически перехватит коммит и соберёт новую версию (обычно **30–60 секунд**).
2. Статус сборки можно отслеживать в панели **Vercel → проект `mizhnami` → Deployments**.
3. После статуса **Ready** обновите **mizhnami.space** (при необходимости с жёстким обновлением `Cmd + Shift + R`).

---

## Переменные окружения в продакшене (Vercel)

Локальный файл `.env` не отправляется на GitHub. Все секреты и ссылки для боевого сайта хранятся в панели Vercel:

**Vercel → проект `mizhnami` → Settings → Environment Variables**

| Переменная | Обязательна | Описание и пример |
| --- | :---: | --- |
| `DJANGO_SECRET_KEY` | Да | Длинная случайная строка (без неё в `DEBUG=0` Django не запустится) |
| `DJANGO_DEBUG` | Нет | В проде должно быть `0` (или не задано — по умолчанию `0`) |
| `TELEGRAM_BOT_TOKEN` | Да | Токен бота от `@BotFather` для доставки заявок с формы |
| `TELEGRAM_CHAT_ID` | Да | ID чата / пользователя, куда бот присылает заявки |
| `TELEGRAM_DIRECT_URL` | Желательно | Прямая ссылка на кнопку Telegram (`https://t.me/ваш_ник`) |
| `WHATSAPP_DIRECT_URL` | Желательно | Прямая ссылка на кнопку WhatsApp (`https://wa.me/380XXXXXXXXX`) |

> **Важно:** После добавления или изменения любой переменной в Vercel нужно вручную пересобрать текущий деплой (**Deployments → ⋯ → Redeploy**), иначе старая сборка продолжит работать со старыми значениями.

---

## Частые проблемы и решения

- **На локальном сервере всё обновилось, а на `mizhnami.space` старые стили:**
  Забыли выполнить `.venv/bin/python manage.py collectstatic --noinput` и закоммитить `staticfiles/`, либо не подняли `?v=...` в `index.html`.
- **На сайте открываются старые ссылки на Telegram / WhatsApp:**
  Обновили `.env` локально, но не обновили `TELEGRAM_DIRECT_URL` / `WHATSAPP_DIRECT_URL` в **Vercel → Settings → Environment Variables** (или не сделали **Redeploy**).
- **Форма на сайте выдаёт ошибку доставки (`502`):**
  Проверьте `TELEGRAM_BOT_TOKEN` и `TELEGRAM_CHAT_ID` в переменных Vercel и убедитесь, что вы написали боту `/start` с нужного аккаунта. Локально это проверяется командой `.venv/bin/python manage.py test_telegram`.
- **Локально `runserver` ругается на `DJANGO_SECRET_KEY` или делает редирект на HTTPS:**
  В `.env` стоит `DJANGO_DEBUG=0`. Запускайте сервер с `DJANGO_DEBUG=1 .venv/bin/python manage.py runserver 127.0.0.1:8001`.
