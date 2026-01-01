from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from asgiref.sync import sync_to_async


def get_language_keyboard():
    """Til tanlash tugmalari"""
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="🇺🇿 O'zbekcha", callback_data="lang_uz"),
            InlineKeyboardButton(text="🇷🇺 Русский", callback_data="lang_ru"),
        ],
        [
            InlineKeyboardButton(text="🇬🇧 English", callback_data="lang_en"),
        ]
    ])
    return keyboard


def get_role_keyboard(language='uz'):
    """Rol tanlash tugmalari"""
    texts = {
        'uz': {
            'driver': '🚗 Haydovchi',
            'passenger': '👤 Yo\'lovchi'
        },
        'ru': {
            'driver': '🚗 Водитель',
            'passenger': '👤 Пассажир'
        },
        'en': {
            'driver': '🚗 Driver',
            'passenger': '👤 Passenger'
        }
    }

    lang_texts = texts.get(language, texts['uz'])

    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text=lang_texts['driver'], callback_data="role_driver"),
        ],
        [
            InlineKeyboardButton(text=lang_texts['passenger'], callback_data="role_passenger"),
        ]
    ])
    return keyboard


def get_route_type_keyboard(language='uz'):
    """Yo'nalish turi tanlash"""
    texts = {
        'uz': {
            'intercity': '🏙️ Shaharlararo',
            'interdistrict': '🏘️ Tumanlararo'
        },
        'ru': {
            'intercity': '🏙️ Между городами',
            'interdistrict': '🏘️ Между районами'
        },
        'en': {
            'intercity': '🏙️ Intercity',
            'interdistrict': '🏘️ Between districts'
        }
    }

    lang_texts = texts.get(language, texts['uz'])

    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=lang_texts['intercity'], callback_data="route_intercity")],
        [InlineKeyboardButton(text=lang_texts['interdistrict'], callback_data="route_interdistrict")],
    ])
    return keyboard


async def get_cities_keyboard(exclude_city_id=None):
    """Shaharlar ro'yxati"""
    from announcements.models import City

    cities = await sync_to_async(list)(
        City.objects.filter(is_active=True).order_by('name_uz')
    )

    buttons = []
    row = []
    for city in cities:
        if exclude_city_id and city.id == exclude_city_id:
            continue

        row.append(InlineKeyboardButton(
            text=city.name_uz,
            callback_data=f"city_{city.id}"
        ))

        if len(row) == 2:
            buttons.append(row)
            row = []

    if row:
        buttons.append(row)

    keyboard = InlineKeyboardMarkup(inline_keyboard=buttons)
    return keyboard


async def get_regions_keyboard():
    """Viloyatlar ro'yxati"""
    from announcements.models import Region

    regions = await sync_to_async(list)(
        Region.objects.all().order_by('name_uz')
    )

    buttons = []
    row = []
    for region in regions:
        row.append(InlineKeyboardButton(
            text=region.name_uz,
            callback_data=f"region_{region.id}"
        ))

        if len(row) == 2:
            buttons.append(row)
            row = []

    if row:
        buttons.append(row)

    keyboard = InlineKeyboardMarkup(inline_keyboard=buttons)
    return keyboard


async def get_districts_keyboard(region_id):
    """Tuman ro'yxati (viloyat bo'yicha)"""
    from announcements.models import District

    districts = await sync_to_async(list)(
        District.objects.filter(region_id=region_id).order_by('name_uz')
    )

    buttons = []
    row = []
    for district in districts:
        row.append(InlineKeyboardButton(
            text=district.name_uz,
            callback_data=f"district_{district.id}"
        ))

        if len(row) == 2:
            buttons.append(row)
            row = []

    if row:
        buttons.append(row)

    # Orqaga tugmasi
    buttons.append([
        InlineKeyboardButton(text="⬅️ Orqaga", callback_data="back_to_regions")
    ])

    keyboard = InlineKeyboardMarkup(inline_keyboard=buttons)
    return keyboard


def get_date_keyboard(language='uz'):
    """Sana tanlash"""
    from datetime import datetime, timedelta

    texts = {
        'uz': {
            'today': '📅 Bugun',
            'tomorrow': '📅 Ertaga',
            'day_after': '📅 Indinga'
        },
        'ru': {
            'today': '📅 Сегодня',
            'tomorrow': '📅 Завтра',
            'day_after': '📅 Послезавтра'
        },
        'en': {
            'today': '📅 Today',
            'tomorrow': '📅 Tomorrow',
            'day_after': '📅 Day after tomorrow'
        }
    }

    lang_texts = texts.get(language, texts['uz'])

    today = datetime.now().date()
    tomorrow = today + timedelta(days=1)
    day_after = today + timedelta(days=2)

    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(
            text=f"{lang_texts['today']} ({today.strftime('%d.%m')})",
            callback_data=f"date_{today.isoformat()}"
        )],
        [InlineKeyboardButton(
            text=f"{lang_texts['tomorrow']} ({tomorrow.strftime('%d.%m')})",
            callback_data=f"date_{tomorrow.isoformat()}"
        )],
        [InlineKeyboardButton(
            text=f"{lang_texts['day_after']} ({day_after.strftime('%d.%m')})",
            callback_data=f"date_{day_after.isoformat()}"
        )],
    ])
    return keyboard


def get_seats_keyboard():
    """O'rindiqlar soni"""
    buttons = []
    row = []
    for i in range(1, 7):
        row.append(InlineKeyboardButton(text=str(i), callback_data=f"seats_{i}"))
        if len(row) == 3:
            buttons.append(row)
            row = []

    if row:
        buttons.append(row)

    keyboard = InlineKeyboardMarkup(inline_keyboard=buttons)
    return keyboard


def get_confirmation_keyboard(language='uz'):
    """Tasdiqlash tugmalari"""
    texts = {
        'uz': {
            'publish': '✅ E\'lon berish',
            'edit': '✏️ O\'zgartirish',
            'cancel': '❌ Bekor qilish'
        },
        'ru': {
            'publish': '✅ Опубликовать',
            'edit': '✏️ Изменить',
            'cancel': '❌ Отменить'
        },
        'en': {
            'publish': '✅ Publish',
            'edit': '✏️ Edit',
            'cancel': '❌ Cancel'
        }
    }

    lang_texts = texts.get(language, texts['uz'])

    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=lang_texts['publish'], callback_data="confirm_publish")],
        [InlineKeyboardButton(text=lang_texts['edit'], callback_data="confirm_edit")],
        [InlineKeyboardButton(text=lang_texts['cancel'], callback_data="confirm_cancel")],
    ])
    return keyboard