![GameScout — Telegram-бот для поиска игр и скидок](docs/cover.png)

<p align="center">
  <a href="https://t.me/gamescout_search_bot"><strong>GameScout в Telegram</strong></a>
  &nbsp; · &nbsp; <a href="#команды">Команды</a>
  &nbsp; · &nbsp; <a href="#запуск">Запуск</a>
  &nbsp; · &nbsp; <a href="#тесты">Тесты</a>
</p>

<p align="center">
  <a href="https://github.com/ersiemore/gamescout-telegram-bot/actions/workflows/tests.yml"><img alt="Тесты GameScout" src="https://github.com/ersiemore/gamescout-telegram-bot/actions/workflows/tests.yml/badge.svg"></a>
</p>

**GameScout** помогает найти игру по названию, выбрать лучшие игры жанра за год или подобрать скидки в пределах бюджета. Результаты сохраняются в личной истории. К найденным играм можно вернуться по дате поиска.

Финальный проект курса «Основы Python. Часть 2» в Skillbox.

## Команды

| Команда | Что делает бот | Что нужно указать |
|---|---|---|
| `/start`, `/help` | Показывает список команд | — |
| `/game_search` | Ищет игры по названию в RAWG | Название и число результатов |
| `/top_games` | Сортирует игры по оценке критиков на Metacritic | Жанр, год и число результатов |
| `/low_price` | Находит самые дешёвые предложения со скидкой в CheapShark | Нижнюю и верхнюю границы цены в долларах США, число результатов |
| `/history` | Показывает запросы и найденные результаты со ссылками | Сегодня, вчера или дату в формате `ДД.ММ.ГГГГ` |
| `/hello_world` | Здоровается с пользователем | Также отвечает на «Привет» |

Можно получить от 1 до 10 результатов за раз. Если ввести недопустимый год, цену или дату, бот попросит исправить ответ. Другая команда прерывает текущий диалог.

## Пример диалога

Вызовите `/top_games`, нажмите **Головоломка**, укажите **2024** и запросите одну игру. Бот покажет карточку с рейтингом, датой выхода, жанрами и ссылкой на RAWG.

![Пример команды /top_games с выбором жанра, года и количества игр](docs/dialogue.png)

*Иллюстрация собрана по сообщениям бота. Игра Orbit и значения в карточке взяты из тестового примера.*

Для скидок бот показывает обычную и сниженную цены, процент скидки, оценку в Steam и ссылку на покупку. Цены могут отличаться в зависимости от региона.

## Запуск

Понадобятся Python 3.11 или новее, собственный токен Telegram и ключ RAWG. Для [офлайн-тестов](#тесты) ключи не нужны.

### 1. Скачайте код

```bash
git clone https://github.com/ersiemore/gamescout-telegram-bot.git
cd gamescout-telegram-bot
```

### 2. Установите зависимости

**Linux и macOS**

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
cp .env.example .env
```

**Windows PowerShell**

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

### 3. Заполните локальный файл `.env`

| Переменная | Где получить |
|---|---|
| `BOT_TOKEN` | Создайте своего бота командой `/newbot` в [@BotFather](https://t.me/BotFather) |
| `RAWG_API_KEY` | Получите ключ в [RAWG](https://rawg.io/apidocs) |

Для запросов к CheapShark отдельный ключ не нужен. Оставьте [.env.example](.env.example) пустым. Настоящие значения храните в `.env`.

### 4. Запустите бота

```bash
python main.py
```

Откройте своего бота в Telegram и отправьте `/start`. Бот получает сообщения через long polling, пока работает процесс Python. Если ключей нет, программа остановится и укажет, какую переменную нужно заполнить.

При первом запуске создаётся локальная база `gamescout.db`. В ней хранятся Telegram ID и имя пользователя, время, параметры поиска и результаты. Файлы с ключами и базой исключены из Git через [.gitignore](.gitignore).

## Тесты

Установите зависимости и выполните команду в активированном окружении.

```bash
python -m unittest discover -s tests -v
```

[Шесть тестов](tests/test_gamescout.py) проверяют параметры поиска, формат карточек, цены и ссылки, а также сохранение и выборку истории по дате и пользователю. Ответы API имитируются, а для базы используется SQLite в памяти. GitHub Actions запускает проверки на Python 3.11 и 3.14.

## Структура проекта

| Файлы | Назначение |
|---|---|
| [main.py](main.py), [loader.py](loader.py), [config.py](config.py) | Загрузка настроек через python-dotenv, создание таблиц и запуск pyTelegramBotAPI |
| [api/](api) | HTTP-запросы через requests к [RAWG](https://rawg.io/apidocs) и [CheapShark](https://www.cheapshark.com/), преобразование ответов в объекты Game и Deal |
| [handlers/](handlers) | Команды, диалоги, проверка ввода и обработка ошибок сервисов |
| [views/](views) | Тексты карточек и кнопки для выбора жанра или даты |
| [database/](database) | Модели Peewee и история запросов в SQLite |
