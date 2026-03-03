"""
Генерирует строку сессии для деплоя на Railway/Render.
Запусти один раз, скопируй строку, добавь в переменные окружения.
"""
import asyncio
from telethon import TelegramClient
from telethon.sessions import StringSession
from telethon.errors import SessionPasswordNeededError

API_ID   = 31010677
API_HASH = "56eb00d520a1671f0bdc981deaafb40f"

async def main():
    client = TelegramClient(StringSession(), API_ID, API_HASH)
    await client.connect()

    phone = input("Номер телефона (+998...): ").strip()
    await client.send_code_request(phone)
    code = input("Код из Telegram: ").strip()

    try:
        await client.sign_in(phone, code)
    except SessionPasswordNeededError:
        password = input("Пароль 2FA: ").strip()
        await client.sign_in(password=password)

    session_string = client.session.save()
    print("\n" + "="*60)
    print("✅ СТРОКА СЕССИИ (скопируй целиком):")
    print("="*60)
    print(session_string)
    print("="*60)
    print("\nДобавь как переменную TG_SESSION_STRING в Railway/Render")
    await client.disconnect()

if __name__ == "__main__":
    asyncio.run(main())
