from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from datetime import datetime, time
from django.conf import settings as django_settings


def format_announcement_for_channel(announcement, user):
    """E'lonni kanal uchun formatlash"""

    # Rol emoji
    role_emoji = '🚗' if user.role == 'driver' else '👤'
    role_text = 'Haydovchi' if user.role == 'driver' else 'Yo\'lovchi'

    # Marshrut - # BILAN
    if announcement.route_type == 'intercity':
        from_location = announcement.from_city.name_uz
        to_location = announcement.to_city.name_uz
        route = f"#{from_location} → #{to_location}"
    else:
        from_location = announcement.from_district.name_uz
        to_location = announcement.to_district.name_uz
        route = f"#{from_location} → #{to_location}"

    # Sana
    date_obj = announcement.departure_date
    if isinstance(date_obj, str):
        date_obj = datetime.fromisoformat(date_obj).date()

    weekdays_uz = {
        0: 'Dushanba',
        1: 'Seshanba',
        2: 'Chorshanba',
        3: 'Payshanba',
        4: 'Juma',
        5: 'Shanba',
        6: 'Yakshanba'
    }
    weekday = weekdays_uz.get(date_obj.weekday(), '')
    date_text = f"{date_obj.strftime('%d.%m.%Y')} ({weekday})"

    # Vaqt
    if announcement.departure_time:
        departure_time = announcement.departure_time
        if isinstance(departure_time, str):
            try:
                hour, minute = map(int, departure_time.split(':'))
                departure_time = time(hour, minute)
            except:
                departure_time = None

        time_text = departure_time.strftime('%H:%M') if departure_time else '⏰ Kelishiladi'
    else:
        time_text = '⏰ Kelishiladi'

    # Narx
    if announcement.price_per_person:
        price_text = f"{int(announcement.price_per_person):,} so'm".replace(',', ' ')
    else:
        price_text = '💰 Kelishiladi'

    # HOLAT - YANGI
    status_emoji = {
        'active': '✅',
        'completed': '✔️',
        'cancelled': '❌'
    }
    status_text = {
        'active': 'Faol',
        'completed': 'Yakunlangan',
        'cancelled': 'Bekor qilingan'
    }

    status_display = f"{status_emoji.get(announcement.status, '❓')} {status_text.get(announcement.status, 'Noma\'lum')}"

    # Asosiy matn
    text = f"""
{role_emoji} <b>{role_text}</b> | E'lon #{announcement.id}

📍 <b>Marshrut:</b> {route}
📅 <b>Sana:</b> {date_text}
🕐 <b>Vaqt:</b> {time_text}
💺 <b>Bo'sh joy:</b> {announcement.seats_available} kishi
💵 <b>Narx:</b> {price_text}
📊 <b>Holat:</b> {status_display}
"""

    # Haydovchi bo'lsa mashina
    if user.role == 'driver':
        try:
            driver_profile = user.driver_profile
            text += f"🚗 <b>Mashina:</b> {driver_profile.car_model}\n"
        except:
            pass

    # Izoh
    if announcement.description:
        text += f"\n📝 <b>Izoh:</b> {announcement.description}\n"

    # Footer
    text += f"""
━━━━━━━━━━━━━━━━
👤 <b>Ism:</b> {user.full_name}
📱 <b>Telefon:</b> {user.phone_number}

📢 @{django_settings.CHANNEL_ID.replace('@', '')}
"""

    return text.strip()


def get_channel_keyboard(announcement):
    """Kanal uchun inline keyboard"""
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(
                text="✅ Bog'lanish",
                url=f"https://t.me/{announcement.user.username}" if announcement.user.username else f"tg://user?id={announcement.user.telegram_id}"
            )
        ],
        [
            InlineKeyboardButton(
                text="📋 E'lon berish",
                url=f"https://t.me/movelink_bot"
            )
        ]
    ])
    return keyboard