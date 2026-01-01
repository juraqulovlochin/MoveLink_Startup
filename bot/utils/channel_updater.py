import asyncio
import logging
from datetime import datetime, timedelta
from asgiref.sync import sync_to_async
from aiogram.exceptions import TelegramBadRequest

logger = logging.getLogger(__name__)


async def update_channel_announcements(bot):
    """Kanalda e'lonlarni yangilash"""
    from announcements.models import Announcement
    from core.models import TelegramUser
    from bot.utils.channel import format_announcement_for_channel, get_channel_keyboard
    from django.conf import settings as django_settings

    try:

        announcements = await sync_to_async(list)(
            Announcement.objects.filter(
                channel_message_id__isnull=False
            ).select_related(
                'user', 'from_city', 'to_city',
                'from_district', 'to_district',
                'user__driver_profile'
            )[:50]
        )

        updated_count = 0
        error_count = 0

        for announcement in announcements:
            try:
                user = announcement.user

                # Yangi matn
                channel_text = format_announcement_for_channel(announcement, user)
                channel_keyboard = get_channel_keyboard(announcement)

                # Kanalda yangilash
                await bot.edit_message_text(
                    chat_id=django_settings.CHANNEL_ID,
                    message_id=announcement.channel_message_id,
                    text=channel_text,
                    reply_markup=channel_keyboard
                )

                updated_count += 1

                # Har 1 sekundda 1 ta (Telegram limit: 20/min)
                await asyncio.sleep(1)

            except TelegramBadRequest as e:
                if "message is not modified" in str(e).lower():
                    # Xabar o'zgarmagan - bu normal
                    pass
                else:
                    error_count += 1
                    logger.warning(f"E'lon #{announcement.id} yangilanmadi: {e}")

            except Exception as e:
                error_count += 1
                logger.error(f"E'lon #{announcement.id} xato: {e}")

        if updated_count > 0:
            logger.info(f"✅ Kanalda {updated_count} ta e'lon yangilandi")

        if error_count > 0:
            logger.warning(f"⚠️ {error_count} ta xato")

    except Exception as e:
        logger.error(f"❌ Channel updater xatosi: {e}")


async def start_channel_updater(bot):
    """Kanal yangilash xizmatini boshlash"""
    logger.info("🔄 Kanal yangilash xizmati ishga tushdi")

    while True:
        try:
            await update_channel_announcements(bot)


            await asyncio.sleep(600)

        except asyncio.CancelledError:
            logger.info("🛑 Kanal yangilash xizmati to'xtatildi")
            break

        except Exception as e:
            logger.error(f"❌ Updater loop xatosi: {e}")
            await asyncio.sleep(60)