"""
Graver Studio — Telegram Lead Monitor
Мониторит ключевые слова в чатах и пересылает уведомления владельцу.
"""

import asyncio
import re
import os
from datetime import datetime
from telethon import TelegramClient, events
from telethon.sessions import StringSession
from telethon.tl.types import Channel, Chat

# ─── КОНФИГУРАЦИЯ ────────────────────────────────────────────────────────────

API_ID   = int(os.getenv("TG_API_ID",   "31010677"))
API_HASH = os.getenv("TG_API_HASH",     "56eb00d520a1671f0bdc981deaafb40f")
SESSION_STRING = os.getenv("TG_SESSION_STRING", "")  # Для Railway/Render

# Ваш Telegram username (без @) — куда слать уведомления
NOTIFY_USERNAME = "XGame_changerx"

# ─── КАНАЛЫ ДЛЯ МОНИТОРИНГА ──────────────────────────────────────────────────
# Добавляй/убирай по необходимости. Формат: username без @, или числовой ID.
CHATS_TO_MONITOR = [
    # ── HR и рекрутинг (прямые ЛПР по welcome-пакам и корп. подаркам) ──
    "hrangels",                  # HR ANGELS — главный HR-чат Узбекистана
    "hrsummit",                  # HR Summit Club — директора по персоналу
    "recruiting_pro",            # Recruiting PRO — 15k+ HR-специалистов СНГ
    "uzbekhruz",                 # Узбекский HR-клуб
    "officemama",                # Офис-менеджеры и ассистенты (закупают подарки)
    "zloihr",                    # Злой HR — активное сообщество HR-ов
    # ── Предприниматели и бизнес Узбекистана ──
    "spotuz",                    # Spot.uz — бизнес и технологии (25k+ предпринимателей)
    "uzum_sellers_chat",         # Чат продавцов Uzum (10k, нужна брендупаковка)
    "uzum_yandex_sellers",       # Uzum & Yandex Sellers
    "business_community_tashkent", # Бизнес-сообщество Ташкента
    # ── Маркетинг, SMM, ивент ──
    "targetologi_uz",            # Таргетологи Узбекистана
    "smmchilar_choyxonasi",      # SMM-специалисты Ташкента
    "uzbekmarketing",            # Marketing.uz — маркетологи
    # ── Ивент-менеджеры ──
    "event24uz",                 # Эвент.uz — ивент-индустрия Узбекистана
    # ── Закупки и снабжение ──
    "optlist_chat",              # ОптЛист — оптовики и поставщики
    "b2b_center_zakupki",        # B2B-Center — закупки и тендеры
    # ── IT-компании (крупнейшие заказчики welcome-паков) ──
    "it_park_uz",                # IT Park Uzbekistan — экосистема IT-компаний
    "tashkent_it_community",     # IT-сообщество Ташкента
]

# ─── КЛЮЧЕВЫЕ СЛОВА ──────────────────────────────────────────────────────────
# Регистронезависимые. Бот сработает если в сообщении есть ХОТЯ БЫ ОДНО слово.
KEYWORDS = [
    # Прямые запросы
    r"гравировк",
    r"нанести логотип",
    r"нанесение логотипа",
    r"брендирован",
    r"брендировани",
    r"мерч",
    r"welcome.?pack",
    r"велком.?пак",
    r"корпоративн.{0,10}подарк",
    r"бизнес.{0,10}сувенир",
    r"сувенир.{0,10}бизнес",
    r"подарк.{0,10}сотрудник",
    r"подарк.{0,10}коллег",
    r"подарк.{0,10}команд",
    r"корпоративн.{0,10}сувенир",
    r"сувенир.{0,10}корпоратив",
    r"именн.{0,10}подарк",
    r"подарк.{0,10}именн",
    # Косвенные запросы (только в комбинации с контекстом)
    r"что подарить.{0,30}(сотрудник|коллег|команд|партнёр|клиент)",
    r"(сотрудник|коллег|команд|партнёр|клиент).{0,30}что подарить",
    r"идеи.{0,20}подарк",
    r"подарк.{0,20}идеи",
    r"поздравить.{0,20}(коллег|сотрудник|команд)",
    r"награждение.{0,20}сотрудник",
    r"новогодн.{0,20}подарк",
    r"подарк.{0,20}новогодн",
    r"8.{0,5}март.{0,20}подарк",
    r"подарк.{0,20}8.{0,5}март",
    r"корпоратив.{0,20}мероприяти",
    r"тимбилдинг",
    r"team.?building",
    # Специфика гравировки и материалов
    r"лазерн.{0,20}гравир",
    r"гравир.{0,20}лазерн",
    r"термокружк",
    r"флешк.{0,10}(логотип|брендир|гравир)",
    r"(логотип|брендир|гравир).{0,10}флешк",
    r"ручк.{0,10}(логотип|брендир|гравир)",
    r"блокнот.{0,10}(логотип|брендир|гравир)",
    r"(логотип|брендир|гравир).{0,10}блокнот",
    r"powerbank.{0,10}(логотип|брендир|гравир)",
    r"(логотип|брендир|гравир).{0,10}powerbank",
    r"нанести.{0,20}(надпись|текст|имя|логотип)",
    # Ивент и корпоративные мероприятия
    r"корпоратив.{0,20}(праздник|вечер|мероприяти|event)",
    r"(праздник|вечер|мероприяти).{0,20}корпоратив",
    r"день.{0,10}компании",
    r"юбилей.{0,10}компании",
    r"открытие.{0,20}офис",
    r"ивент.{0,20}(подарк|сувенир|мерч)",
    r"(подарк|сувенир|мерч).{0,20}ивент",
    # Онбординг и HR-процессы
    r"онбординг",
    r"onboarding",
    r"адаптаци.{0,20}сотрудник",
    r"новый.{0,10}сотрудник.{0,20}(подарок|набор|пак|kit)",
    r"(подарок|набор|пак|kit).{0,20}новый.{0,10}сотрудник",
    r"starter.?kit",
    r"gift.?set",
    r"корпоративн.{0,10}(набор|kit|комплект)",
    # Награждение и мотивация
    r"лучший.{0,20}сотрудник",
    r"сотрудник.{0,20}месяц",
    r"мотивационн.{0,20}подарк",
    r"(приз|награда|трофей).{0,20}(сотрудник|команд|коллег)",
    # Узбекские ключевые слова (узбекский язык)
    r"sovg.{0,5}a",              # sovg'a = подарок
    r"korporativ.{0,20}sovg",
    r"xodim.{0,20}sovg",         # xodim = сотрудник
    r"brendlash",                # брендирование
    r"gravyura",                 # гравировка
    r"logotip.{0,20}(bosish|qo.{0,3}yish|naqsh)",
]

# Компилируем паттерны один раз
PATTERNS = [re.compile(kw, re.IGNORECASE | re.DOTALL) for kw in KEYWORDS]

# ─── ВСПОМОГАТЕЛЬНЫЕ ФУНКЦИИ ─────────────────────────────────────────────────

def matches_keywords(text: str) -> list[str]:
    """Возвращает список совпавших ключевых слов."""
    if not text:
        return []
    matched = []
    for i, pattern in enumerate(PATTERNS):
        if pattern.search(text):
            matched.append(KEYWORDS[i])
    return matched


def format_notification(event, chat_name: str, matched: list[str]) -> str:
    """Формирует текст уведомления."""
    sender = ""
    if event.sender:
        first = getattr(event.sender, "first_name", "") or ""
        last  = getattr(event.sender, "last_name",  "") or ""
        uname = getattr(event.sender, "username",   "") or ""
        sender = f"{first} {last}".strip()
        if uname:
            sender += f" (@{uname})"

    msg_text = (event.raw_text or "")[:500]
    if len(event.raw_text or "") > 500:
        msg_text += "…"

    # Ссылка на сообщение
    chat_username = getattr(event.chat, "username", None)
    if chat_username:
        msg_link = f"https://t.me/{chat_username}/{event.id}"
    else:
        msg_link = "—"

    keywords_str = ", ".join(f"`{k}`" for k in matched[:3])
    time_str = datetime.now().strftime("%d.%m.%Y %H:%M")

    return (
        f"🔔 **Новый лид — Graver Studio Monitor**\n\n"
        f"📍 **Чат:** {chat_name}\n"
        f"👤 **Автор:** {sender or '—'}\n"
        f"🕐 **Время:** {time_str}\n"
        f"🔑 **Ключевые слова:** {keywords_str}\n\n"
        f"💬 **Сообщение:**\n{msg_text}\n\n"
        f"🔗 **Ссылка:** {msg_link}"
    )

# ─── ОСНОВНАЯ ЛОГИКА ─────────────────────────────────────────────────────────

async def main():
    # Если задана строка сессии (Railway/Render) — используем её
    # Иначе используем файл сессии (локальный запуск)
    if SESSION_STRING:
        session = StringSession(SESSION_STRING)
    else:
        session = "graver_monitor_session"

    client = TelegramClient(session, API_ID, API_HASH)
    await client.start()

    print("✅ Авторизация успешна!")

    # Получаем числовой ID пользователя для уведомлений
    notify_entity = await client.get_entity(NOTIFY_USERNAME)
    notify_id = notify_entity.id
    print(f"✅ Уведомления будут отправляться: {NOTIFY_USERNAME} (ID: {notify_id})")

    # Подключаемся к чатам и собираем entity
    monitored = {}
    for chat_handle in CHATS_TO_MONITOR:
        try:
            entity = await client.get_entity(chat_handle)
            chat_name = getattr(entity, "title", chat_handle)
            monitored[entity.id] = chat_name
            print(f"  ✅ Подключён: {chat_name} (@{chat_handle})")
        except Exception as e:
            print(f"  ⚠️  Не удалось подключиться к @{chat_handle}: {e}")

    if not monitored:
        print("❌ Ни один чат не доступен. Убедитесь что аккаунт состоит в этих чатах.")
        return

    print(f"\n🚀 Мониторинг запущен. Слежу за {len(monitored)} чатами.\n")

    @client.on(events.NewMessage(chats=list(monitored.keys())))
    async def handler(event):
        text = event.raw_text or ""
        matched = matches_keywords(text)
        if not matched:
            return

        chat_name = monitored.get(event.chat_id, str(event.chat_id))
        notification = format_notification(event, chat_name, matched)

        try:
            await client.send_message(notify_id, notification, parse_mode="md")
            print(f"[{datetime.now().strftime('%H:%M:%S')}] Лид из {chat_name}: {matched[0]}")
        except Exception as e:
            print(f"Ошибка отправки уведомления: {e}")

    await client.run_until_disconnected()


if __name__ == "__main__":
    asyncio.run(main())
