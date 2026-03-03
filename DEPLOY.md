# Деплой Graver Monitor на Railway (24/7)

## Почему Railway?

- Бесплатный тариф: 500 часов/месяц (хватит на 20 дней)
- Платный: $5/месяц — работает всегда
- Простой деплой через GitHub

---

## Шаг 1 — Получить строку сессии (Session String)

Вместо файла `.session` на сервере используем строку сессии.
Запусти на своём компьютере (или здесь):

```bash
python3 get_session_string.py
```

Скрипт выведет строку вида: `1BVtsOKABu3Q...` — сохрани её.

---

## Шаг 2 — Загрузить код на GitHub

1. Создай приватный репозиторий на github.com
2. Загрузи файлы: `monitor.py`, `requirements.txt`, `Procfile`
3. **НЕ загружай** `.session` файл и `.env`

---

## Шаг 3 — Деплой на Railway

1. Зайди на [railway.app](https://railway.app) → New Project → Deploy from GitHub
2. Выбери репозиторий
3. В настройках проекта → Variables добавь:

| Переменная | Значение |
|---|---|
| `TG_API_ID` | `31010677` |
| `TG_API_HASH` | `56eb00d520a1671f0bdc981deaafb40f` |
| `TG_SESSION_STRING` | (строка из шага 1) |

4. Deploy → готово!

---

## Альтернатива: запуск на VPS (если есть)

```bash
# Установить зависимости
pip3 install telethon

# Запустить в фоне через screen
screen -S monitor
python3 monitor.py
# Ctrl+A, D — отсоединиться от screen

# Проверить что работает
screen -r monitor
```

---

## Мониторинг работы

Логи в Railway: Dashboard → Deployments → View Logs

Бот молчит пока никто не пишет ключевые слова — это нормально.
