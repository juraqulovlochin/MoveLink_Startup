from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
from asgiref.sync import sync_to_async
from datetime import datetime, time, date
from django.conf import settings as django_settings

from bot.keyboards.inline import get_confirmation_keyboard
from bot.keyboards.reply import get_main_menu_keyboard
from bot.utils.texts import get_text
from core.models import TelegramUser
from announcements.models import Announcement
from bot.utils.states import EditAnnouncementStates

router = Router()


@router.message(F.text.in_(['📋 Mening e\'lonlarim', '📋 Мои объявления', '📋 My announcements']))
async def show_my_announcements(message: Message, state: FSMContext):
    """Mening e'lonlarim - Faqat faol va mudati o'tmagan"""
    await state.clear()

    user = await sync_to_async(TelegramUser.objects.get)(telegram_id=message.from_user.id)
    today = date.today()

    announcements = await sync_to_async(list)(
        Announcement.objects.filter(
            user=user,
            status='active',
            departure_date__gte=today
        ).select_related('from_city', 'to_city', 'from_district', 'to_district')
        .order_by('departure_date', 'departure_time')
    )

    expired_count = await sync_to_async(
        Announcement.objects.filter(
            user=user,
            status='active',
            departure_date__lt=today
        ).count
    )()

    if not announcements:
        no_announcements_text = {
            'uz': f'📋 Sizda faol e\'lonlar yo\'q.\n\n{"⏰ Mudati o\'tgan: " + str(expired_count) + " ta" if expired_count > 0 else ""}\n\nYangi e\'lon yaratish: ➕ E\'lon yaratish',
            'ru': f'📋 У вас нет активных объявлений.\n\n{"⏰ Просрочено: " + str(expired_count) if expired_count > 0 else ""}\n\nСоздать объявление: ➕ Создать объявление',
            'en': f'📋 You don\'t have active announcements.\n\n{"⏰ Expired: " + str(expired_count) if expired_count > 0 else ""}\n\nCreate announcement: ➕ Create announcement'
        }
        await message.answer(no_announcements_text.get(user.language, no_announcements_text['uz']))
        return

    header_text = {
        'uz': f'''📋 <b>Mening faol e'lonlarim</b>

✅ Faol: {len(announcements)} ta
{"⏰ Mudati o'tgan: " + str(expired_count) + " ta" if expired_count > 0 else ""}

E'lonlaringiz sana bo'yicha tartiblangan:
''',
        'ru': f'''📋 <b>Мои активные объявления</b>

✅ Активных: {len(announcements)}
{"⏰ Просроченных: " + str(expired_count) if expired_count > 0 else ""}

Ваши объявления отсортированы по дате:
''',
        'en': f'''📋 <b>My active announcements</b>

✅ Active: {len(announcements)}
{"⏰ Expired: " + str(expired_count) if expired_count > 0 else ""}

Your announcements sorted by date:
'''
    }

    await message.answer(header_text.get(user.language, header_text['uz']))

    for announcement in announcements:
        await show_single_announcement(message, user, announcement)


async def show_single_announcement(message: Message, user: TelegramUser, announcement: Announcement):
    """Bitta e'lonni ko'rsatish"""

    if announcement.route_type == 'intercity':
        route = f"{announcement.from_city.name_uz} → {announcement.to_city.name_uz}"
    else:
        route = f"{announcement.from_district.name_uz} → {announcement.to_district.name_uz}"

    date_obj = announcement.departure_date
    if isinstance(date_obj, str):
        date_obj = datetime.fromisoformat(date_obj).date()

    weekdays = {
        'uz': {0: 'Dushanba', 1: 'Seshanba', 2: 'Chorshanba', 3: 'Payshanba', 4: 'Juma', 5: 'Shanba', 6: 'Yakshanba'},
        'ru': {0: 'Понедельник', 1: 'Вторник', 2: 'Среда', 3: 'Четверг', 4: 'Пятница', 5: 'Суббота', 6: 'Воскресенье'},
        'en': {0: 'Monday', 1: 'Tuesday', 2: 'Wednesday', 3: 'Thursday', 4: 'Friday', 5: 'Saturday', 6: 'Sunday'}
    }

    weekday = weekdays.get(user.language, weekdays['uz']).get(date_obj.weekday(), '')
    date_text = f"{date_obj.strftime('%d.%m.%Y')} ({weekday})"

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

    if announcement.price_per_person:
        price_text = f"{int(announcement.price_per_person):,} so'm".replace(',', ' ')
    else:
        price_text = '💰 Kelishiladi'

    text = f"""
----------------
📋 E'lon #{announcement.id}

📍 <b>Marshrut:</b> {route}
📅 <b>Sana:</b> {date_text}
🕐 <b>Vaqt:</b> {time_text}
💺 <b>Bo'sh joy:</b> {announcement.seats_available} kishi
💵 <b>Narx:</b> {price_text}
"""

    if user.role == 'driver':
        try:
            driver_profile = await sync_to_async(lambda: user.driver_profile)()
            text += f"🚗 <b>Mashina:</b> {driver_profile.car_model}\n"
        except:
            pass

    if announcement.description:
        text += f"\n📝 <b>Izoh:</b> {announcement.description}\n"

    views_count = await sync_to_async(announcement.views.count)()
    text += f"\n👁 Ko'rishlar: {views_count} ta"

    from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

    buttons_text = {
        'uz': {
            'edit': '✏️ O\'zgartirish',
            'delete': '🗑 O\'chirish',
            'close': '❌ Yopish'
        },
        'ru': {
            'edit': '✏️ Изменить',
            'delete': '🗑 Удалить',
            'close': '❌ Закрыть'
        },
        'en': {
            'edit': '✏️ Edit',
            'delete': '🗑 Delete',
            'close': '❌ Close'
        }
    }

    lang_buttons = buttons_text.get(user.language, buttons_text['uz'])

    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(
                text=lang_buttons['edit'],
                callback_data=f"edit_ann_{announcement.id}"
            ),
            InlineKeyboardButton(
                text=lang_buttons['delete'],
                callback_data=f"delete_ann_{announcement.id}"
            )
        ],
        [
            InlineKeyboardButton(
                text=lang_buttons['close'],
                callback_data=f"close_ann_{announcement.id}"
            )
        ]
    ])

    await message.answer(text.strip(), reply_markup=keyboard)


# ===== TAHRIRLASH =====

@router.callback_query(F.data.startswith("edit_ann_"))
async def edit_announcement(callback: CallbackQuery, state: FSMContext):
    """E'lonni tahrirlash - nimani o'zgartirish kerakligini tanlash"""
    await state.clear()

    announcement_id = int(callback.data.split("_")[2])
    user = await sync_to_async(TelegramUser.objects.get)(telegram_id=callback.from_user.id)

    announcement = await sync_to_async(
        Announcement.objects.filter(id=announcement_id, user=user).first
    )()

    if not announcement:
        await callback.answer("❌ E'lon topilmadi", show_alert=True)
        return

    edit_text = {
        'uz': f"""✏️ <b>E'lonni tahrirlash</b>

E'lon #{announcement.id}

Nimani o'zgartirmoqchisiz?""",
        'ru': f"""✏️ <b>Редактировать объявление</b>

Объявление #{announcement.id}

Что вы хотите изменить?""",
        'en': f"""✏️ <b>Edit announcement</b>

Announcement #{announcement.id}

What would you like to change?"""
    }

    from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

    buttons_text = {
        'uz': {
            'date': '📅 Sanani',
            'time': '🕐 Vaqtni',
            'seats': '💺 Bo\'sh joylar',
            'price': '💵 Narxni',
            'description': '📝 Izohni',
            'cancel': '❌ Bekor qilish'
        },
        'ru': {
            'date': '📅 Дату',
            'time': '🕐 Время',
            'seats': '💺 Места',
            'price': '💵 Цену',
            'description': '📝 Описание',
            'cancel': '❌ Отмена'
        },
        'en': {
            'date': '📅 Date',
            'time': '🕐 Time',
            'seats': '💺 Seats',
            'price': '💵 Price',
            'description': '📝 Description',
            'cancel': '❌ Cancel'
        }
    }

    lang_buttons = buttons_text.get(user.language, buttons_text['uz'])

    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text=lang_buttons['date'], callback_data=f"editfield_date_{announcement_id}"),
            InlineKeyboardButton(text=lang_buttons['time'], callback_data=f"editfield_time_{announcement_id}")
        ],
        [
            InlineKeyboardButton(text=lang_buttons['seats'], callback_data=f"editfield_seats_{announcement_id}"),
            InlineKeyboardButton(text=lang_buttons['price'], callback_data=f"editfield_price_{announcement_id}")
        ],
        [
            InlineKeyboardButton(text=lang_buttons['description'],
                                 callback_data=f"editfield_description_{announcement_id}")
        ],
        [
            InlineKeyboardButton(text=lang_buttons['cancel'], callback_data=f"editcancel_{announcement_id}")
        ]
    ])

    await callback.message.edit_text(edit_text.get(user.language, edit_text['uz']), reply_markup=keyboard)
    await state.update_data(announcement_id=announcement_id)
    await callback.answer()


# SANANI TAHRIRLASH (FSM bilan)
@router.callback_query(F.data.startswith("editfield_date_"))
async def edit_date_start(callback: CallbackQuery, state: FSMContext):
    """Sanani tahrirlash"""
    announcement_id = int(callback.data.split("_")[2])
    user = await sync_to_async(TelegramUser.objects.get)(telegram_id=callback.from_user.id)

    text = {
        'uz': "📅 Yangi sanani kiriting (dd.mm.yyyy) yoki /skip:",
        'ru': "📅 Введите новую дату (dd.mm.yyyy) или /skip:",
        'en': "📅 Enter new date (dd.mm.yyyy) or /skip:"
    }

    await callback.message.edit_text(text.get(user.language, text['uz']))
    await state.update_data(announcement_id=announcement_id)
    await state.set_state(EditAnnouncementStates.editing_date)
    await callback.answer()


@router.message(EditAnnouncementStates.editing_date)
async def process_date_edit(message: Message, state: FSMContext):
    """Sanani saqlash"""
    from bot.bot import bot
    from bot.utils.channel import format_announcement_for_channel, get_channel_keyboard
    import re

    data = await state.get_data()
    announcement_id = data['announcement_id']

    user = await sync_to_async(TelegramUser.objects.get)(telegram_id=message.from_user.id)
    announcement = await sync_to_async(
        Announcement.objects.select_related('user', 'from_city', 'to_city', 'from_district', 'to_district').get
    )(id=announcement_id, user=user)

    if message.text == '/skip':
        pass  # Keep current
    else:
        if not re.match(r'^\d{2}\.\d{2}\.\d{4}$', message.text):
            await message.answer("❌ Noto'g'ri format. Masalan: 15.12.2025")
            return
        try:
            date_obj = datetime.strptime(message.text, '%d.%m.%Y').date()
            announcement.departure_date = date_obj
        except:
            await message.answer("❌ Noto'g'ri sana.")
            return

    await sync_to_async(announcement.save)()

    # Kanalda yangilash
    if announcement.channel_message_id:
        try:
            await bot.edit_message_text(
                chat_id=django_settings.CHANNEL_ID,
                message_id=announcement.channel_message_id,
                text=format_announcement_for_channel(announcement, user),
                reply_markup=get_channel_keyboard(announcement)
            )
        except Exception as e:
            print(f"⚠️ Kanal xatosi: {e}")

    await message.answer("✅ Sana o'zgartirildi!")
    await state.clear()

    # Tahrirlash menyusiga qaytish
    from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

    buttons_text = {
        'uz': {'back': '◀️ Tahrirlashga qaytish'},
        'ru': {'back': '◀️ Назад к редактированию'},
        'en': {'back': '◀️ Back to editing'}
    }

    lang_buttons = buttons_text.get(user.language, buttons_text['uz'])

    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=lang_buttons['back'], callback_data=f"edit_ann_{announcement_id}")]
    ])

    await message.answer(
        text={
            'uz': "Yana nima o'zgartirmoqchisiz?",
            'ru': "Что еще хотите изменить?",
            'en': "What else would you like to change?"
        }.get(user.language),
        reply_markup=keyboard
    )


# VAQTNI TAHRIRLASH (FSM bilan)
@router.callback_query(F.data.startswith("editfield_time_"))
async def edit_time_start(callback: CallbackQuery, state: FSMContext):
    """Vaqtni tahrirlash"""
    announcement_id = int(callback.data.split("_")[2])
    user = await sync_to_async(TelegramUser.objects.get)(telegram_id=callback.from_user.id)

    text = {
        'uz': "🕐 Yangi vaqtni kiriting (10:00) yoki /skip:",
        'ru': "🕐 Введите новое время (10:00) или /skip:",
        'en': "🕐 Enter new time (10:00) or /skip:"
    }

    await callback.message.edit_text(text.get(user.language, text['uz']))
    await state.update_data(announcement_id=announcement_id)
    await state.set_state(EditAnnouncementStates.editing_time)
    await callback.answer()


@router.message(EditAnnouncementStates.editing_time)
async def process_time_edit(message: Message, state: FSMContext):
    """Vaqtni saqlash"""
    from bot.bot import bot
    from bot.utils.channel import format_announcement_for_channel, get_channel_keyboard
    import re

    data = await state.get_data()
    announcement_id = data['announcement_id']

    user = await sync_to_async(TelegramUser.objects.get)(telegram_id=message.from_user.id)
    announcement = await sync_to_async(
        Announcement.objects.select_related('user', 'from_city', 'to_city', 'from_district', 'to_district').get
    )(id=announcement_id, user=user)

    if message.text == '/skip':
        announcement.departure_time = None
    else:
        if not re.match(r'^([01]?[0-9]|2[0-3]):[0-5][0-9]$', message.text):
            await message.answer("❌ Noto'g'ri format. Masalan: 10:00")
            return
        announcement.departure_time = message.text

    await sync_to_async(announcement.save)()

    # Kanalda yangilash
    if announcement.channel_message_id:
        try:
            await bot.edit_message_text(
                chat_id=django_settings.CHANNEL_ID,
                message_id=announcement.channel_message_id,
                text=format_announcement_for_channel(announcement, user),
                reply_markup=get_channel_keyboard(announcement)
            )
        except Exception as e:
            print(f"⚠️ Kanal xatosi: {e}")

    await message.answer("✅ Vaqt o'zgartirildi!")
    await state.clear()

    # Tahrirlash menyusiga qaytish
    from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

    buttons_text = {
        'uz': {'back': '◀️ Tahrirlashga qaytish'},
        'ru': {'back': '◀️ Назад к редактированию'},
        'en': {'back': '◀️ Back to editing'}
    }

    lang_buttons = buttons_text.get(user.language, buttons_text['uz'])

    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=lang_buttons['back'], callback_data=f"edit_ann_{announcement_id}")]
    ])

    await message.answer(
        text={
            'uz': "Yana nima o'zgartirmoqchisiz?",
            'ru': "Что еще хотите изменить?",
            'en': "What else would you like to change?"
        }.get(user.language),
        reply_markup=keyboard
    )


# BO'SH JOYLARNI TAHRIRLASH (FSM bilan)
@router.callback_query(F.data.startswith("editfield_seats_"))
async def edit_seats_start(callback: CallbackQuery, state: FSMContext):
    """Bo'sh joylarni tahrirlash"""
    announcement_id = int(callback.data.split("_")[2])
    user = await sync_to_async(TelegramUser.objects.get)(telegram_id=callback.from_user.id)

    text = {
        'uz': "💺 Yangi bo'sh joylar sonini kiriting (1-8) yoki /skip:",
        'ru': "💺 Введите новое количество мест (1-8) или /skip:",
        'en': "💺 Enter new seats number (1-8) or /skip:"
    }

    await callback.message.edit_text(text.get(user.language, text['uz']))
    await state.update_data(announcement_id=announcement_id)
    await state.set_state(EditAnnouncementStates.editing_seats)
    await callback.answer()


@router.message(EditAnnouncementStates.editing_seats)
async def process_seats_edit(message: Message, state: FSMContext):
    """Bo'sh joylarni saqlash"""
    from bot.bot import bot
    from bot.utils.channel import format_announcement_for_channel, get_channel_keyboard

    data = await state.get_data()
    announcement_id = data['announcement_id']

    user = await sync_to_async(TelegramUser.objects.get)(telegram_id=message.from_user.id)
    announcement = await sync_to_async(
        Announcement.objects.select_related('user', 'from_city', 'to_city', 'from_district', 'to_district').get
    )(id=announcement_id, user=user)

    if message.text == '/skip':
        pass  # Keep current
    else:
        try:
            seats = int(message.text)
            if not 1 <= seats <= 8:
                raise ValueError
            announcement.seats_available = seats
        except:
            await message.answer("❌ Noto'g'ri son. 1 dan 8 gacha bo'lishi kerak.")
            return

    await sync_to_async(announcement.save)()

    # Kanalda yangilash
    if announcement.channel_message_id:
        try:
            await bot.edit_message_text(
                chat_id=django_settings.CHANNEL_ID,
                message_id=announcement.channel_message_id,
                text=format_announcement_for_channel(announcement, user),
                reply_markup=get_channel_keyboard(announcement)
            )
        except Exception as e:
            print(f"⚠️ Kanal xatosi: {e}")

    await message.answer("✅ Bo'sh joylar o'zgartirildi!")
    await state.clear()

    # Tahrirlash menyusiga qaytish
    from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

    buttons_text = {
        'uz': {'back': '◀️ Tahrirlashga qaytish'},
        'ru': {'back': '◀️ Назад к редактированию'},
        'en': {'back': '◀️ Back to editing'}
    }

    lang_buttons = buttons_text.get(user.language, buttons_text['uz'])

    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=lang_buttons['back'], callback_data=f"edit_ann_{announcement_id}")]
    ])

    await message.answer(
        text={
            'uz': "Yana nima o'zgartirmoqchisiz?",
            'ru': "Что еще хотите изменить?",
            'en': "What else would you like to change?"
        }.get(user.language),
        reply_markup=keyboard
    )


# NARXNI TAHRIRLASH (FSM bilan)
@router.callback_query(F.data.startswith("editfield_price_"))
async def edit_price_start(callback: CallbackQuery, state: FSMContext):
    """Narxni tahrirlash"""
    announcement_id = int(callback.data.split("_")[2])
    user = await sync_to_async(TelegramUser.objects.get)(telegram_id=callback.from_user.id)

    text = {
        'uz': "💵 Yangi narxni kiriting (50000) yoki /skip:",
        'ru': "💵 Введите новую цену (50000) или /skip:",
        'en': "💵 Enter new price (50000) or /skip:"
    }

    await callback.message.edit_text(text.get(user.language, text['uz']))
    await state.update_data(announcement_id=announcement_id)
    await state.set_state(EditAnnouncementStates.editing_price)
    await callback.answer()


@router.message(EditAnnouncementStates.editing_price)
async def process_price_edit(message: Message, state: FSMContext):
    """Narxni saqlash"""
    from bot.bot import bot
    from bot.utils.channel import format_announcement_for_channel, get_channel_keyboard

    data = await state.get_data()
    announcement_id = data['announcement_id']

    user = await sync_to_async(TelegramUser.objects.get)(telegram_id=message.from_user.id)
    announcement = await sync_to_async(
        Announcement.objects.select_related('user', 'from_city', 'to_city', 'from_district', 'to_district').get
    )(id=announcement_id, user=user)

    if message.text == '/skip':
        announcement.price_per_person = None
    else:
        try:
            price = float(message.text.replace(' ', ''))
            announcement.price_per_person = price
        except:
            await message.answer("❌ Noto'g'ri narx. Faqat raqam kiriting.")
            return

    await sync_to_async(announcement.save)()

    # Kanalda yangilash
    if announcement.channel_message_id:
        try:
            await bot.edit_message_text(
                chat_id=django_settings.CHANNEL_ID,
                message_id=announcement.channel_message_id,
                text=format_announcement_for_channel(announcement, user),
                reply_markup=get_channel_keyboard(announcement)
            )
        except Exception as e:
            print(f"⚠️ Kanal xatosi: {e}")

    await message.answer("✅ Narx o'zgartirildi!")
    await state.clear()

    # Tahrirlash menyusiga qaytish
    from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

    buttons_text = {
        'uz': {'back': '◀️ Tahrirlashga qaytish'},
        'ru': {'back': '◀️ Назад к редактированию'},
        'en': {'back': '◀️ Back to editing'}
    }

    lang_buttons = buttons_text.get(user.language, buttons_text['uz'])

    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=lang_buttons['back'], callback_data=f"edit_ann_{announcement_id}")]
    ])

    await message.answer(
        text={
            'uz': "Yana nima o'zgartirmoqchisiz?",
            'ru': "Что еще хотите изменить?",
            'en': "What else would you like to change?"
        }.get(user.language),
        reply_markup=keyboard
    )


# IZOHNI TAHRIRLASH (FSM bilan)
@router.callback_query(F.data.startswith("editfield_description_"))
async def edit_description_start(callback: CallbackQuery, state: FSMContext):
    """Izohni tahrirlash"""
    announcement_id = int(callback.data.split("_")[2])
    user = await sync_to_async(TelegramUser.objects.get)(telegram_id=callback.from_user.id)

    text = {
        'uz': "📝 Yangi izohni kiriting yoki /skip:",
        'ru': "📝 Введите новое описание или /skip:",
        'en': "📝 Enter new description or /skip:"
    }

    await callback.message.edit_text(text.get(user.language, text['uz']))
    await state.update_data(announcement_id=announcement_id)
    await state.set_state(EditAnnouncementStates.editing_description)
    await callback.answer()


@router.message(EditAnnouncementStates.editing_description)
async def process_description_edit(message: Message, state: FSMContext):
    """Izohni saqlash"""
    from bot.bot import bot
    from bot.utils.channel import format_announcement_for_channel, get_channel_keyboard

    data = await state.get_data()
    announcement_id = data['announcement_id']

    user = await sync_to_async(TelegramUser.objects.get)(telegram_id=message.from_user.id)
    announcement = await sync_to_async(
        Announcement.objects.select_related('user', 'from_city', 'to_city', 'from_district', 'to_district').get
    )(id=announcement_id, user=user)

    if message.text == '/skip':
        announcement.description = None
    else:
        announcement.description = message.text

    await sync_to_async(announcement.save)()

    # Kanalda yangilash
    if announcement.channel_message_id:
        try:
            await bot.edit_message_text(
                chat_id=django_settings.CHANNEL_ID,
                message_id=announcement.channel_message_id,
                text=format_announcement_for_channel(announcement, user),
                reply_markup=get_channel_keyboard(announcement)
            )
        except Exception as e:
            print(f"⚠️ Kanal xatosi: {e}")

    await message.answer("✅ Izoh o'zgartirildi!")
    await state.clear()

    # Tahrirlash menyusiga qaytish
    from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

    buttons_text = {
        'uz': {'back': '◀️ Tahrirlashga qaytish'},
        'ru': {'back': '◀️ Назад к редактированию'},
        'en': {'back': '◀️ Back to editing'}
    }

    lang_buttons = buttons_text.get(user.language, buttons_text['uz'])

    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=lang_buttons['back'], callback_data=f"edit_ann_{announcement_id}")]
    ])

    await message.answer(
        text={
            'uz': "Yana nima o'zgartirmoqchisiz?",
            'ru': "Что еще хотите изменить?",
            'en': "What else would you like to change?"
        }.get(user.language),
        reply_markup=keyboard
    )


# TAHRIRLASHNI BEKOR QILISH
@router.callback_query(F.data.startswith("editcancel_"))
async def cancel_edit(callback: CallbackQuery, state: FSMContext):
    """Tahrirlashni bekor qilish"""
    user = await sync_to_async(TelegramUser.objects.get)(telegram_id=callback.from_user.id)

    await callback.message.edit_text("❌ Tahrirlash bekor qilindi")
    await state.clear()
    await callback.answer()


# ===== O'CHIRISH =====

@router.callback_query(F.data.startswith("delete_ann_"))
async def delete_announcement_confirm(callback: CallbackQuery, state: FSMContext):
    """O'chirishni tasdiqlash"""
    await state.clear()

    announcement_id = int(callback.data.split("_")[2])
    user = await sync_to_async(TelegramUser.objects.get)(telegram_id=callback.from_user.id)

    announcement = await sync_to_async(
        Announcement.objects.filter(id=announcement_id, user=user).first
    )()

    if not announcement:
        await callback.answer("❌ E'lon topilmadi", show_alert=True)
        return

    from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="✅ Ha, o'chirish", callback_data=f"confirmdelete_{announcement_id}")],
        [InlineKeyboardButton(text="❌ Yo'q", callback_data=f"canceldelete_{announcement_id}")]
    ])

    await callback.message.edit_text(
        f"🗑 E'lon #{announcement.id} ni o'chirmoqchimisiz?\n\n⚠️ Bu amalni bekor qilib bo'lmaydi!",
        reply_markup=keyboard)
    await callback.answer()


@router.callback_query(F.data.startswith("confirmdelete_"))
async def delete_announcement_confirmed(callback: CallbackQuery, state: FSMContext):
    """E'lonni o'chirish"""
    await state.clear()

    from bot.bot import bot

    announcement_id = int(callback.data.split("_")[1])
    user = await sync_to_async(TelegramUser.objects.get)(telegram_id=callback.from_user.id)

    announcement = await sync_to_async(
        Announcement.objects.filter(id=announcement_id, user=user).first
    )()

    if not announcement:
        await callback.answer("❌ E'lon topilmadi", show_alert=True)
        return

    # Kanal xabarni o'chirish
    if announcement.channel_message_id:
        try:
            await bot.delete_message(
                chat_id=django_settings.CHANNEL_ID,
                message_id=announcement.channel_message_id
            )
        except Exception as e:
            print(f"⚠️ Kanal xabarini o'chirishda xatolik: {e}")

    await sync_to_async(announcement.delete)()

    await callback.message.edit_text(f"✅ E'lon #{announcement_id} o'chirildi!")
    await callback.answer()


@router.callback_query(F.data.startswith("canceldelete_"))
async def delete_cancelled(callback: CallbackQuery, state: FSMContext):
    """O'chirishni bekor qilish"""
    await state.clear()
    await callback.message.edit_text("❌ O'chirish bekor qilindi")
    await callback.answer()


@router.callback_query(F.data.startswith("close_ann_"))
async def close_announcement(callback: CallbackQuery, state: FSMContext):
    """E'lonni yopish"""
    await state.clear()

    from bot.bot import bot
    from bot.utils.channel import format_announcement_for_channel, get_channel_keyboard

    announcement_id = int(callback.data.split("_")[2])
    user = await sync_to_async(TelegramUser.objects.get)(telegram_id=callback.from_user.id)

    announcement = await sync_to_async(
        Announcement.objects.select_related('user', 'from_city', 'to_city', 'from_district', 'to_district').filter(
            id=announcement_id, user=user).first
    )()

    if not announcement:
        await callback.answer("❌ E'lon topilmadi", show_alert=True)
        return

    announcement.status = 'completed'
    await sync_to_async(announcement.save)()

    # Kanalda yangilash
    if announcement.channel_message_id:
        try:
            await bot.edit_message_text(
                chat_id=django_settings.CHANNEL_ID,
                message_id=announcement.channel_message_id,
                text=format_announcement_for_channel(announcement, user),
                reply_markup=get_channel_keyboard(announcement)
            )
        except Exception as e:
            print(f"⚠️ Kanal xatosi: {e}")

    await callback.message.edit_text(f"✅ E'lon #{announcement.id} yopildi!")
    await callback.answer()


@router.callback_query(F.data == "main_menu")
async def back_to_main_menu(callback: CallbackQuery, state: FSMContext):
    """Bosh menyuga qaytish"""
    await state.clear()
    user = await sync_to_async(TelegramUser.objects.get)(telegram_id=callback.from_user.id)

    main_menu_text = {
        'uz': '🏠 Bosh menyu',
        'ru': '🏠 Главное меню',
        'en': '🏠 Main menu'
    }

    await callback.message.edit_text(main_menu_text.get(user.language))
    await callback.answer()