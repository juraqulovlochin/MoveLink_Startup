from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
from asgiref.sync import sync_to_async
from datetime import datetime, timedelta

from bot.keyboards.inline import get_date_keyboard
from bot.keyboards.reply import get_main_menu_keyboard
from bot.utils.texts import get_text
from core.models import TelegramUser
from announcements.models import Announcement, AnnouncementView

router = Router()


@router.message(F.text.in_(['🔍 Qidirish', '🔍 Поиск', '🔍 Search']))
async def search_announcements(message: Message, state: FSMContext):
    """E'lonlarni qidirish"""
    user = await sync_to_async(TelegramUser.objects.get)(telegram_id=message.from_user.id)

    # Foydalanuvchi roliga qarab qidirish
    if user.role == 'driver':
        # Haydovchi yo'lovchilarni qidiradi
        search_role = 'passenger'
        search_text = {
            'uz': '🔍 <b>Yo\'lovchilar qidirilmoqda...</b>\n\nSizning yo\'nalishingizga mos yo\'lovchilar:',
            'ru': '🔍 <b>Поиск пассажиров...</b>\n\nПассажиры по вашему направлению:',
            'en': '🔍 <b>Searching for passengers...</b>\n\nPassengers matching your route:'
        }
    else:
        # Yo'lovchi haydovchilarni qidiradi
        search_role = 'driver'
        search_text = {
            'uz': '🔍 <b>Haydovchilar qidirilmoqda...</b>\n\nSizning yo\'nalishingizga mos haydovchilar:',
            'ru': '🔍 <b>Поиск водителей...</b>\n\nВодители по вашему направлению:',
            'en': '🔍 <b>Searching for drivers...</b>\n\nDrivers matching your route:'
        }

    await message.answer(search_text.get(user.language, search_text['uz']))

    # Foydalanuvchining oxirgi e'lonini topish
    user_announcement = await sync_to_async(
        Announcement.objects.select_related('from_city', 'to_city', 'from_district', 'to_district', 'user').filter(
            user=user,
            status='active'
        ).order_by('-created_at').first
    )()

    if not user_announcement:
        no_announcement_text = {
            'uz': '❌ Sizda faol e\'lon yo\'q.\n\nAvval e\'lon yarating: ➕ E\'lon yaratish',
            'ru': '❌ У вас нет активных объявлений.\n\nСначала создайте объявление: ➕ Создать объявление',
            'en': '❌ You don\'t have active announcements.\n\nCreate announcement first: ➕ Create announcement'
        }
        await message.answer(no_announcement_text.get(user.language, no_announcement_text['uz']))
        return

    # Mos e'lonlarni qidirish
    matching_announcements = await find_matching_announcements(user_announcement, search_role)

    if not matching_announcements:
        no_results_text = {
            'uz': '😔 Hozircha mos e\'lonlar topilmadi.\n\nKeyinroq qayta urinib ko\'ring.',
            'ru': '😔 Пока не найдено подходящих объявлений.\n\nПопробуйте позже.',
            'en': '😔 No matching announcements found yet.\n\nTry again later.'
        }
        await message.answer(no_results_text.get(user.language, no_results_text['uz']))
        return

    # E'lonlarni ko'rsatish
    await show_announcement_list(message, user, matching_announcements, 0)


async def find_matching_announcements(user_announcement, search_role):
    """Mos e'lonlarni topish"""
    from django.db.models import Q

    # Asosiy filtr
    filters = Q(status='active') & Q(user__role=search_role)

    # Marshrut bo'yicha filter
    if user_announcement.route_type == 'intercity':
        # Shaharlararo: bir xil marshrut
        filters &= Q(
            route_type='intercity',
            from_city=user_announcement.from_city,
            to_city=user_announcement.to_city
        )
    else:
        # Tumanlararo: bir xil yoki yaqin tumanlar
        filters &= Q(
            route_type='interdistrict',
            from_district=user_announcement.from_district,
            to_district=user_announcement.to_district
        )

    # Sana bo'yicha filter (bir xil kun yoki +/- 1 kun)
    date_from = user_announcement.departure_date - timedelta(days=1)
    date_to = user_announcement.departure_date + timedelta(days=1)
    filters &= Q(departure_date__gte=date_from, departure_date__lte=date_to)

    # O'z e'lonini chiqarib tashlash
    filters &= ~Q(id=user_announcement.id)

    # Qidirish
    announcements = await sync_to_async(list)(
        Announcement.objects.filter(filters)
        .select_related('user', 'from_city', 'to_city', 'from_district', 'to_district')
        .order_by('-created_at')[:20]
    )

    return announcements


async def show_announcement_list(message: Message, user: TelegramUser, announcements, current_index):
    """E'lonlar ro'yxatini ko'rsatish"""
    if current_index >= len(announcements):
        current_index = 0

    announcement = announcements[current_index]
    announcement_user = announcement.user

    # E'lonni formatlash
    text = await format_announcement_detail(announcement, announcement_user, user.language)

    # Ko'rishni qayd etish
    await sync_to_async(AnnouncementView.objects.get_or_create)(
        announcement=announcement,
        user=user
    )

    # Klaviatura
    from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

    buttons = []

    # Navigatsiya tugmalari
    nav_row = []
    if current_index > 0:
        nav_row.append(InlineKeyboardButton(text="⬅️", callback_data=f"nav_{current_index - 1}"))

    nav_row.append(InlineKeyboardButton(
        text=f"{current_index + 1}/{len(announcements)}",
        callback_data="nav_current"
    ))

    if current_index < len(announcements) - 1:
        nav_row.append(InlineKeyboardButton(text="➡️", callback_data=f"nav_{current_index + 1}"))

    buttons.append(nav_row)

    # Bog'lanish tugmasi
    contact_text = {
        'uz': '📞 Bog\'lanish',
        'ru': '📞 Связаться',
        'en': '📞 Contact'
    }

    if announcement_user.username:
        buttons.append([InlineKeyboardButton(
            text=contact_text.get(user.language, contact_text['uz']),
            url=f"https://t.me/{announcement_user.username}"
        )])
    else:
        buttons.append([InlineKeyboardButton(
            text=contact_text.get(user.language, contact_text['uz']),
            url=f"tg://user?id={announcement_user.telegram_id}"
        )])

    keyboard = InlineKeyboardMarkup(inline_keyboard=buttons)

    # State ga saqlash (navigatsiya uchun)
    from aiogram.fsm.state import State, StatesGroup

    class SearchStates(StatesGroup):
        viewing_results = State()

    await message.answer(text, reply_markup=keyboard)

    # State'ga ma'lumotlarni saqlash
    from bot.utils.states import SearchStates
    await message.bot.fsm.storage.set_data(
        bot=message.bot,
        chat=message.chat.id,
        user=message.from_user.id,
        data={
            'announcements': [a.id for a in announcements],
            'current_index': current_index
        }
    )


async def format_announcement_detail(announcement, announcement_user, language='uz'):
    """E'lon batafsil ko'rinishi"""

    # Rol
    role_emoji = '🚗' if announcement_user.role == 'driver' else '👤'
    role_text = {
        'uz': 'Haydovchi' if announcement_user.role == 'driver' else 'Yo\'lovchi',
        'ru': 'Водитель' if announcement_user.role == 'driver' else 'Пассажир',
        'en': 'Driver' if announcement_user.role == 'driver' else 'Passenger'
    }

    # Marshrut
    if announcement.route_type == 'intercity':
        route = f"{announcement.from_city.name_uz} → {announcement.to_city.name_uz}"
    else:
        route = f"{announcement.from_district.name_uz} → {announcement.to_district.name_uz}"

    # Sana
    date_obj = announcement.departure_date
    if isinstance(date_obj, str):
        date_obj = datetime.fromisoformat(date_obj).date()

    weekdays = {
        'uz': {0: 'Dushanba', 1: 'Seshanba', 2: 'Chorshanba', 3: 'Payshanba', 4: 'Juma', 5: 'Shanba', 6: 'Yakshanba'},
        'ru': {0: 'Понедельник', 1: 'Вторник', 2: 'Среда', 3: 'Четверг', 4: 'Пятница', 5: 'Суббота', 6: 'Воскресенье'},
        'en': {0: 'Monday', 1: 'Tuesday', 2: 'Wednesday', 3: 'Thursday', 4: 'Friday', 5: 'Saturday', 6: 'Sunday'}
    }

    weekday = weekdays.get(language, weekdays['uz']).get(date_obj.weekday(), '')
    date_text = f"{date_obj.strftime('%d.%m.%Y')} ({weekday})"

    # Vaqt
    if announcement.departure_time:
        from datetime import time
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

    # Asosiy matn
    text = f"""
{role_emoji} <b>{role_text.get(language, role_text['uz'])}</b> | E'lon #{announcement.id}

📍 <b>Marshrut:</b> {route}
📅 <b>Sana:</b> {date_text}
🕐 <b>Vaqt:</b> {time_text}
💺 <b>Joy:</b> {announcement.seats_available} kishi
💵 <b>Narx:</b> {price_text}
"""


    if announcement_user.role == 'driver':
        try:
            driver_profile = await sync_to_async(lambda: announcement_user.driver_profile)()
            text += f"🚗 <b>Mashina:</b> {driver_profile.car_model}\n"
        except:
            pass

    # Izoh
    if announcement.description:
        text += f"\n📝 <b>Izoh:</b> {announcement.description}\n"

    # Foydalanuvchi ma'lumoti
    text += f"""
━━━━━━━━━━━━━━━━
👤 <b>Ism:</b> {announcement_user.full_name}
📱 <b>Telefon:</b> {announcement_user.phone_number}
"""

    # Ko'rishlar soni
    views_count = await sync_to_async(announcement.views.count)()
    text += f"\n👁 Ko'rishlar: {views_count}"

    return text.strip()


# Navigatsiya handleri
@router.callback_query(F.data.startswith("nav_"))
async def navigate_announcements(callback: CallbackQuery, state: FSMContext):
    """E'lonlar orasida navigatsiya"""
    if callback.data == "nav_current":
        await callback.answer()
        return

    new_index = int(callback.data.split("_")[1])

    user = await sync_to_async(TelegramUser.objects.get)(telegram_id=callback.from_user.id)

    await callback.answer("Navigatsiya ustida ishlanmoqda...")