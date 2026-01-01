import asyncio
from aiogram import Bot
from dotenv import load_dotenv
import os

load_dotenv()


async def get_channel_info():
    bot = Bot(token=os.getenv('BOT_TOKEN'))

    # Kanal username orqali ma'lumot olish
    channel_username = '@movelink_channel'  # O'zingizni kanal username

    try:
        chat = await bot.get_chat(channel_username)
        print(f"✅ Kanal topildi!")
        print(f"ID: {chat.id}")
        print(f"Title: {chat.title}")
        print(f"Username: @{chat.username}")
        print(f"Type: {chat.type}")

        # .env uchun
        print(f"\n📝 .env fayliga qo'shing:")
        print(f"CHANNEL_ID=@{chat.username}")
        print(f"CHANNEL_CHAT_ID={chat.id}")
    except Exception as e:
        print(f"❌ Xatolik: {e}")
        print("\nTekshiring:")
        print("1. Bot kanalga admin qilingangan bo'lishi kerak")
        print("2. Kanal username to'g'ri yozilgan bo'lishi kerak")
        print("3. Kanal public bo'lishi kerak")

    await bot.session.close()


if __name__ == '__main__':
    asyncio.run(get_channel_info())