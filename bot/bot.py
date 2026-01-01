import asyncio
import logging
from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage
from django.conf import settings as django_settings

# Logging sozlash
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Bot va Dispatcher
bot = Bot(token=django_settings.BOT_TOKEN, parse_mode='HTML')

# Memory Storage
storage = MemoryStorage()
logger.info("✅ MemoryStorage ishlatilmoqda")

dp = Dispatcher(storage=storage)

# Background task uchun
background_tasks = set()


async def on_startup():
    """Bot ishga tushganda"""
    logger.info("🚀 Bot ishga tushmoqda...")

    # Bot ma'lumotlarini olish
    bot_info = await bot.get_me()
    logger.info(f"✅ Bot tayyor: @{bot_info.username}")

    # Kanal yangilash xizmatini boshlash
    from bot.utils.channel_updater import start_channel_updater

    task = asyncio.create_task(start_channel_updater(bot))
    background_tasks.add(task)
    task.add_done_callback(background_tasks.discard)

    logger.info("✅ Background tasks boshlandi")


async def on_shutdown():
    """Bot to'xtaganda"""
    logger.info("🛑 Bot to'xtatilmoqda...")

    # Background tasklarni to'xtatish
    for task in background_tasks:
        task.cancel()

    await asyncio.gather(*background_tasks, return_exceptions=True)

    await bot.session.close()
    logger.info("👋 Bot to'xtatildi")


async def start_bot():
    """Botni ishga tushirish"""
    try:
        # Startup
        await on_startup()

        # Handlerlarni import qilish
        from bot.handlers import start, announcement, search, user_settings, my_announcements,chanelga_utish

        # Routerlarni qo'shish
        dp.include_router(start.router)
        dp.include_router(announcement.router)
        dp.include_router(search.router)
        dp.include_router(user_settings.router)
        dp.include_router(my_announcements.router)
        dp.include_router(chanelga_utish.router)


        # Polling boshlash
        logger.info("✅ Polling boshlandi!")
        await dp.start_polling(bot, allowed_updates=dp.resolve_used_update_types())

    except KeyboardInterrupt:
        logger.info("⚠️ Bot to'xtatildi (Ctrl+C)")

    except Exception as e:
        logger.error(f"❌ Xatolik: {e}", exc_info=True)

    finally:
        await on_shutdown()


def run_bot():
    """Django management command uchun"""
    try:
        asyncio.run(start_bot())
    except KeyboardInterrupt:
        logger.info("👋 Bot to'xtatildi")