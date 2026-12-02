# Mini App «FreshLife28» — как выложить и открыть в Telegram

Собрано: `index.html` (113 КБ, данные внутри), `figures/` (26 схем + обложка).
Пересборка после правок глав:

```bash
cd "C:/Users/Admin/Documents/Проект дышите свободно (ДС)/книга"
env -u PYTHONPATH ../telegram/.venv/Scripts/python.exe app/build_app.py
```

## 1. Хостинг (нужен HTTPS — Telegram не открывает http и file://)

### Вариант A. GitHub Pages (бесплатно, 2 минуты)

```bash
cd "C:/Users/Admin/Documents/Проект дышите свободно (ДС)/книга/app"
git init -b main && git add -A && git commit -m "book mini app"
gh repo create fl28-book --public --source=. --push
gh api -X POST repos/Gustafor/fl28-book/pages -f "source[branch]=main" -f "source[path]=/"
```

Через минуту адрес: `https://gustafor.github.io/fl28-book/`.
**Важно:** публичный репозиторий = рукопись в открытом доступе. Если это не ок — вариант B.

### Вариант B. Cloudflare Pages (приватно, drag & drop)

1. dash.cloudflare.com → Workers & Pages → Create → Pages → Upload assets.
2. Перетащить папку `app` целиком. Получишь `https://<имя>.pages.dev`.
3. Репозиторий не нужен, доступ к исходникам не публикуется.

### Вариант C. Проверка на телефоне без хостинга

```bash
winget install --id Cloudflare.cloudflared -e
cloudflared tunnel --url http://localhost:8000
```

В другом окне: `python -m http.server 8000` в папке `app`. Ссылка вида `https://xxx.trycloudflare.com` живёт, пока открыт туннель.

## 2. Бот и кнопка запуска

1. @BotFather → `/newbot` → имя `FreshLife28 Книга`, юзернейм вида `fl28_book_bot` → получить токен.
2. `/setmenubutton` → выбрать бота → https://твой-адрес/ → текст кнопки: `Читать книгу`.
3. `/newapp` → выбрать бота → задать short name `book` → прямая ссылка `t.me/fl28_book_bot/book`.
4. `/setcommands` → `start - Открыть книгу`.
5. Добавить бота в группу-блокнот → в чате появится кнопка меню, открывающая приложение прямо из группы.

Токен в чат не присылай: положи в файл `telegram/.bot_token` — скрипт `tg_bot_setup.py` сам настроит меню и команды.

## 3. Что уже умеет приложение

- Список глав с прогрессом (0/7), «Продолжить чтение» на первую непрочитанную.
- Чтение: 26 схем внутри текста, врезки, чек-листы с сохранением галочек.
- Поиск по заголовкам и тексту глав.
- Тема Telegram: цвета берутся из `--tg-theme-*`, тёмная тема работает без правок.
- Нативная кнопка «Назад», тактильный отклик при завершении главы.
- Прогресс хранится в Telegram CloudStorage (или localStorage в браузере).

## 4. Что можно добавить дальше

- Проверка `initData` на бэкенде (подпись) — если появятся платные разделы или закрытый контент.
- Telegram Stars для продажи доступа к книге/программе (XTR, подписки с Bot API 8.0).
- `shareMessage` — «поделиться цитатой» в любой чат.
- Push-напоминания: ежедневная глава, чек-лист вечером.
- Главная Mini App через BotFather → кнопка «Launch app» на профиле бота + попадание в Apps-таб поиска.
