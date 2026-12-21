# skills

Готовые навыки для агентов с примерами, инструментами и проверкой результата.

[English](README.md)

## Скиллы

- [**Sport Wrapped**](skills/sport-wrapped/SKILL.md) — спортивный год в одном вертикальном видео для Reels. Агент собирает тренировки, сверяет дубли, подбирает фото, находит интересные факты и делает монтаж. Внутри 14 типов слайдов, крупные цифры, анимированные графики, мягкие свуши и примерка интерфейса Reels. [Скачать ZIP](https://raw.githubusercontent.com/trixdade/skills/main/dist/sport-wrapped.zip)

[![Четыре кадра из демонстрационного ролика](previews/sport-wrapped/frames.jpg)](skills/sport-wrapped/)

[Посмотреть переходы](previews/sport-wrapped/motion.gif) · [Проверить кадры с интерфейсом Reels](previews/sport-wrapped/overlay.jpg)

## Как начать

Скачай [архив целиком](https://raw.githubusercontent.com/trixdade/skills/main/dist/sport-wrapped.zip), прикрепи к чату с агентом, который умеет читать файлы и запускать код, и напиши ему следующее.

> Распакуй Sport Wrapped, прочитай SKILL.md и собери мой спортивный год в ролик для Reels. Сначала уточни, где взять тренировки и фото. Покажи спорные дни, а перед экспортом — как слайды выглядят с кнопками Reels. Видео сделай на русском.

Для постоянной установки положи папку `sport-wrapped` целиком в `~/.codex/skills/` или `~/.claude/skills/`. В Windows папка пользователя открывается через `%USERPROFILE%`. В новом чате Codex можно вызвать `$sport-wrapped`, в Claude Code — `/sport-wrapped`.

## Что понадобится

- **Тренировки.** Достаточно одного источника. Скрипт читает Apple Health, выгрузку активностей Strava с английскими заголовками, CSV из Strong и [обычную таблицу](skills/sport-wrapped/references/data.md). Другие источники, например Garmin, Pacero или Dawn Patrol, агент приводит к общей таблице из доступных записей.
- **Снимки.** Выбери папку или альбом, разреши поиск по конкретным датам либо оставь графику без фотографий. Есть [маршруты для Mac и Windows с iPhone и Android](skills/sport-wrapped/references/sources.md). Скилл сам не получает доступ к фотоплёнке.
- **Звук.** Можно дать свой трек для монтажа или оставить свуши и добавить песню в Reels.
- **Инструменты.** Для демо и интерактивного HTML без фото достаточно Python 3.10+. Для MP4 нужны Node.js, Playwright, Chromium, FFmpeg и ffprobe. Подробнее в [инструкции по запуску](skills/sport-wrapped/references/run.md).

Чтобы увидеть пример без доступа к своим данным, попроси агента запустить `demo --lang ru` в новой папке. Все цифры в примере вымышлены. Не клади личные данные и готовые ролики в публичный репозиторий.

## Инструменты

- [Сборка ролика](skills/sport-wrapped/scripts/wrap.py)
- [Сборка ZIP](tools/package.py)
- [Тесты импорта и приватности](tests/test_sport_wrapped.py)
