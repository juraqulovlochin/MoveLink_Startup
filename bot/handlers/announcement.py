from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
from asgiref.sync import sync_to_async
import re
from datetime import datetime

from bot.keyboards.inline import (
    get_route_type_keyboard,
    get_cities_keyboard,
    get_regions_keyboard,
    get_districts_keyboard,
    get_date_keyboard,
    get_seats_keyboard,
    get_confirmation_keyboard
)
from bot.keyboards.reply import get_main_menu_keyboard
from bot.utils.states import AnnouncementStates
from bot.utils.texts import get_text
from core.models import TelegramUser
from announcements.models import City, Region, District, Announcement

router = Router()


@router.message(F.text.in_(['➕ E\'lon yaratish', '➕ Создать объявление', '➕ Create announcement']))
async def create_announcement(message: Message, state: FSMContext):
    """E'lon yaratish boshlash"""
    user = await sync_to_async(TelegramUser.objects.get)(telegram_id=message.from_user.id)

    text = get_text('choose_route_type', user.language)
    await message.answer(text, reply_markup=get_route_type_keyboard(user.language))
    await state.set_state(AnnouncementStates.choosing_route_type)


@router.callback_query(F.data.startswith("route_"))
async def process_route_type(callback: CallbackQuery, state: FSMContext):
    """Yo'nalish turini tanlash"""
    route_type = callback.data.split("_")[1]

    user = await sync_to_async(TelegramUser.objects.get)(telegram_id=callback.from_user.id)

    await state.update_data(route_type=route_type)

    if route_type == 'intercity':
        text = get_text('choose_from_city', user.language)
        keyboard = await get_cities_keyboard()
        await callback.message.edit_text(text, reply_markup=keyboard)
        await state.set_state(AnnouncementStates.choosing_from_city)
    else:
        text = get_text('choose_from_region', user.language)
        keyboard =await get_regions_keyboard()
        await callback.message.edit_text(text, reply_markup=keyboard)
        await state.set_state(AnnouncementStates.choosing_from_region)

    await callback.answer()


# SHAHARLARARO
@router.callback_query(F.data.startswith("city_"), AnnouncementStates.choosing_from_city)
async def process_from_city(callback: CallbackQuery, state: FSMContext):
    """Boshlanish shahrini tanlash"""
    city_id = int(callback.data.split("_")[1])
    city = await sync_to_async(City.objects.get)(id=city_id)

    user = await sync_to_async(TelegramUser.objects.get)(telegram_id=callback.from_user.id)

    await state.update_data(from_city_id=city_id, from_city_name=city.name_uz)

    text = get_text('choose_to_city', user.language)
    keyboard = await get_cities_keyboard(exclude_city_id=city_id)
    await callback.message.edit_text(text, reply_markup=keyboard)
    await state.set_state(AnnouncementStates.choosing_to_city)
    await callback.answer()


@router.callback_query(F.data.startswith("city_"), AnnouncementStates.choosing_to_city)
async def process_to_city(callback: CallbackQuery, state: FSMContext):
    """Borish shahrini tanlash"""
    city_id = int(callback.data.split("_")[1])

    data = await state.get_data()
    if city_id == data.get('from_city_id'):
        user = await sync_to_async(TelegramUser.objects.get)(telegram_id=callback.from_user.id)
        await callback.answer(get_text('same_location', user.language), show_alert=True)
        return

    city = await sync_to_async(City.objects.get)(id=city_id)
    user = await sync_to_async(TelegramUser.objects.get)(telegram_id=callback.from_user.id)

    await state.update_data(to_city_id=city_id, to_city_name=city.name_uz)

    text = get_text('choose_date', user.language)
    await callback.message.edit_text(text, reply_markup=get_date_keyboard(user.language))
    await state.set_state(AnnouncementStates.choosing_date)
    await callback.answer()


# TUMANLARARO
@router.callback_query(F.data.startswith("region_"), AnnouncementStates.choosing_from_region)
async def process_from_region(callback: CallbackQuery, state: FSMContext):
    """Boshlanish viloyatini tanlash"""
    region_id = int(callback.data.split("_")[1])
    region = await sync_to_async(Region.objects.get)(id=region_id)

    user = await sync_to_async(TelegramUser.objects.get)(telegram_id=callback.from_user.id)

    await state.update_data(from_region_id=region_id)

    text = get_text('choose_from_district', user.language)
    keyboard = await get_districts_keyboard(region_id)
    await callback.message.edit_text(text, reply_markup=keyboard)
    await state.set_state(AnnouncementStates.choosing_from_district)
    await callback.answer()


@router.callback_query(F.data.startswith("district_"), AnnouncementStates.choosing_from_district)
async def process_from_district(callback: CallbackQuery, state: FSMContext):
    """Boshlanish tumanini tanlash"""
    district_id = int(callback.data.split("_")[1])
    district = await sync_to_async(District.objects.select_related('region').get)(id=district_id)

    user = await sync_to_async(TelegramUser.objects.get)(telegram_id=callback.from_user.id)

    await state.update_data(
        from_district_id=district_id,
        from_district_name=f"{district.region.name_uz}, {district.name_uz}"
    )

    text = get_text('choose_to_region', user.language)
    keyboard = await get_regions_keyboard()
    await callback.message.edit_text(text, reply_markup=keyboard)
    await state.set_state(AnnouncementStates.choosing_to_region)
    await callback.answer()


@router.callback_query(F.data.startswith("region_"), AnnouncementStates.choosing_to_region)
async def process_to_region(callback: CallbackQuery, state: FSMContext):
    """Borish viloyatini tanlash"""
    region_id = int(callback.data.split("_")[1])
    region = await sync_to_async(Region.objects.get)(id=region_id)

    user = await sync_to_async(TelegramUser.objects.get)(telegram_id=callback.from_user.id)

    await state.update_data(to_region_id=region_id)

    text = get_text('choose_to_district', user.language)
    keyboard = await get_districts_keyboard(region_id)
    await callback.message.edit_text(text, reply_markup=keyboard)
    await state.set_state(AnnouncementStates.choosing_to_district)
    await callback.answer()


@router.callback_query(F.data.startswith("district_"), AnnouncementStates.choosing_to_district)
async def process_to_district(callback: CallbackQuery, state: FSMContext):
    """Borish tumanini tanlash"""
    district_id = int(callback.data.split("_")[1])

    data = await state.get_data()
    if district_id == data.get('from_district_id'):
        user = await sync_to_async(TelegramUser.objects.get)(telegram_id=callback.from_user.id)
        await callback.answer(get_text('same_location', user.language), show_alert=True)
        return

    district = await sync_to_async(District.objects.select_related('region').get)(id=district_id)
    user = await sync_to_async(TelegramUser.objects.get)(telegram_id=callback.from_user.id)

    await state.update_data(
        to_district_id=district_id,
        to_district_name=f"{district.region.name_uz}, {district.name_uz}"
    )

    text = get_text('choose_date', user.language)
    await callback.message.edit_text(text, reply_markup=get_date_keyboard(user.language))
    await state.set_state(AnnouncementStates.choosing_date)
    await callback.answer()


# SANA VA VAQT
@router.callback_query(F.data.startswith("date_"))
async def process_date(callback: CallbackQuery, state: FSMContext):
    """Sanani tanlash"""
    date_str = callback.data.split("_")[1]

    user = await sync_to_async(TelegramUser.objects.get)(telegram_id=callback.from_user.id)

    await state.update_data(departure_date=date_str)

    text = get_text('enter_time', user.language)
    await callback.message.edit_text(text)
    await state.set_state(AnnouncementStates.entering_time)
    await callback.answer()


@router.message(AnnouncementStates.entering_time)
async def process_time(message: Message, state: FSMContext):
    """Vaqtni kiritish"""
    user = await sync_to_async(TelegramUser.objects.get)(telegram_id=message.from_user.id)

    if message.text == '/skip':
        await state.update_data(departure_time=None)
    else:
        # Vaqt formatini tekshirish
        if not re.match(r'^([01]?[0-9]|2[0-3]):[0-5][0-9]$', message.text):
            await message.answer(get_text('invalid_time', user.language))
            return

        await state.update_data(departure_time=message.text)

    text = get_text('enter_seats', user.language)
    await message.answer(text, reply_markup=get_seats_keyboard())
    await state.set_state(AnnouncementStates.entering_seats)


@router.callback_query(F.data.startswith("seats_"))
async def process_seats(callback: CallbackQuery, state: FSMContext):
    """O'rindiqlar sonini tanlash"""
    seats = int(callback.data.split("_")[1])

    user = await sync_to_async(TelegramUser.objects.get)(telegram_id=callback.from_user.id)

    await state.update_data(seats_available=seats)

    text = get_text('enter_price', user.language)
    await callback.message.edit_text(text)
    await state.set_state(AnnouncementStates.entering_price)
    await callback.answer()


@router.message(AnnouncementStates.entering_price)
async def process_price(message: Message, state: FSMContext):
    """Narxni kiritish"""
    user = await sync_to_async(TelegramUser.objects.get)(telegram_id=message.from_user.id)

    if message.text == '/skip':
        await state.update_data(price_per_person=None)
    else:
        # Narxni tekshirish
        if not message.text.replace(' ', '').isdigit():
            await message.answer(get_text('invalid_price', user.language))
            return

        price = float(message.text.replace(' ', ''))
        await state.update_data(price_per_person=price)

    text = get_text('enter_description', user.language)
    await message.answer(text)
    await state.set_state(AnnouncementStates.entering_description)


@router.message(AnnouncementStates.entering_description)
async def process_description(message: Message, state: FSMContext):
    """Izohni kiritish"""
    user = await sync_to_async(TelegramUser.objects.get)(telegram_id=message.from_user.id)

    if message.text == '/skip':
        await state.update_data(description=None)
    else:
        await state.update_data(description=message.text)

    # E'lonni ko'rsatish
    await show_announcement_preview(message, state, user)


async def show_announcement_preview(message: Message, state: FSMContext, user: TelegramUser):
    """E'lon ko'rinishini ko'rsatish"""
    data = await state.get_data()

    # Marshrut
    if data['route_type'] == 'intercity':
        from_location = data['from_city_name']
        to_location = data['to_city_name']
    else:
        from_location = data['from_district_name']
        to_location = data['to_district_name']

    # Rol
    role_text = '🚗 Haydovchi' if user.role == 'driver' else '👤 Yo\'lovchi'

    # Vaqt
    time_text = data.get('departure_time', 'Ko\'rsatilmagan')

    # Narx
    price = data.get('price_per_person')
    price_text = f"{int(price):,} so'm".replace(',', ' ') if price else 'Kelishiladi'

    # Izoh
    description = data.get('description', 'Yo\'q')

    # Sana formatlash
    date_obj = datetime.fromisoformat(data['departure_date'])
    date_text = date_obj.strftime('%d.%m.%Y')

    text = get_text('announcement_preview', user.language,
                    name=user.full_name,
                    phone=user.phone_number,
                    role=role_text,
                    from_location=from_location,
                    to_location=to_location,
                    date=date_text,
                    time=time_text,
                    seats=data['seats_available'],
                    price=price_text,
                    description=description)

    await message.answer(text, reply_markup=get_confirmation_keyboard(user.language))
    await state.set_state(AnnouncementStates.confirming_announcement)


# TASDIQLASH
@router.callback_query(F.data == "confirm_publish")
async def confirm_publish(callback: CallbackQuery, state: FSMContext):
    """E'lonni tasdiqlash va saqlash"""
    from bot.bot import bot
    from bot.utils.channel import format_announcement_for_channel, get_channel_keyboard
    from django.conf import settings

    user = await sync_to_async(TelegramUser.objects.get)(telegram_id=callback.from_user.id)
    data = await state.get_data()

    try:
        # E'lonni yaratish
        announcement_data = {
            'user': user,
            'route_type': data['route_type'],
            'departure_date': data['departure_date'],
            'seats_available': data['seats_available'],
            'status': 'active'
        }

        # Vaqt (ixtiyoriy)
        if data.get('departure_time'):
            announcement_data['departure_time'] = data['departure_time']

        # Narx (ixtiyoriy)
        if data.get('price_per_person'):
            announcement_data['price_per_person'] = data['price_per_person']

        # Izoh (ixtiyoriy)
        if data.get('description'):
            announcement_data['description'] = data['description']

        # Shaharlararo yoki Tumanlararo
        if data['route_type'] == 'intercity':
            from_city = await sync_to_async(City.objects.get)(id=data['from_city_id'])
            to_city = await sync_to_async(City.objects.get)(id=data['to_city_id'])
            announcement_data['from_city'] = from_city
            announcement_data['to_city'] = to_city
        else:
            from_district = await sync_to_async(District.objects.get)(id=data['from_district_id'])
            to_district = await sync_to_async(District.objects.get)(id=data['to_district_id'])
            from_region = await sync_to_async(Region.objects.get)(id=data['from_region_id'])
            to_region = await sync_to_async(Region.objects.get)(id=data['to_region_id'])

            announcement_data['from_district'] = from_district
            announcement_data['to_district'] = to_district
            announcement_data['from_region'] = from_region
            announcement_data['to_region'] = to_region

        # Saqlash
        announcement = await sync_to_async(Announcement.objects.create)(**announcement_data)

        # KANALGA JOYLASHTIRISH
        try:
            channel_text = format_announcement_for_channel(announcement, user)
            channel_keyboard = get_channel_keyboard(announcement)

            # Kanalga yuborish
            channel_message = await bot.send_message(
                chat_id=settings.CHANNEL_ID,
                text=channel_text,
                reply_markup=channel_keyboard
            )

            # Message ID ni saqlash
            announcement.channel_message_id = channel_message.message_id
            await sync_to_async(announcement.save)()

            success_text = {
                'uz': f"""✅ <b>E'lon muvaffaqiyatli yaratildi va kanalga joylandi!</b>

E'lon raqami: #{announcement.id}

📢 Kanalingizni ko'rish: {settings.CHANNEL_ID}

Sizga mos yo'lovchilar/haydovchilar topilishini kutamiz!

Boshqa e'lonlarni ko'rish uchun "🔍 Qidirish" tugmasini bosing.""",
                'ru': f"""✅ <b>Объявление успешно создано и размещено в канале!</b>

Номер объявления: #{announcement.id}

📢 Просмотр канала: {settings.CHANNEL_ID}

Ждем, когда найдутся подходящие пассажиры/водители!

Для просмотра других объявлений нажмите "🔍 Поиск".""",
                'en': f"""✅ <b>Announcement created and posted to channel successfully!</b>

Announcement number: #{announcement.id}

📢 View channel: {settings.CHANNEL_ID}

Waiting for suitable passengers/drivers!

To view other announcements, press "🔍 Search"."""
            }

        except Exception as channel_error:
            # Agar kanalga joylashtirish muvaffaqiyatsiz bo'lsa
            success_text = {
                'uz': f"""✅ <b>E'lon muvaffaqiyatli yaratildi!</b>

E'lon raqami: #{announcement.id}

⚠️ Kanalga joylashtirish kutilmoqda...

Boshqa e'lonlarni ko'rish uchun "🔍 Qidirish" tugmasini bosing.""",
                'ru': f"""✅ <b>Объявление успешно создано!</b>

Номер объявления: #{announcement.id}

⚠️ Размещение в канале ожидается...

Для просмотра других объявлений нажмите "🔍 Поиск".""",
                'en': f"""✅ <b>Announcement created successfully!</b>

Announcement number: #{announcement.id}

⚠️ Channel posting pending...

To view other announcements, press "🔍 Search"."""
            }
            print(f"Kanal xatosi: {channel_error}")

        await callback.message.edit_text(
            success_text.get(user.language, success_text['uz']),
            reply_markup=None
        )
        await callback.message.answer(
            "Asosiy menyu:",
            reply_markup=get_main_menu_keyboard(user.role, user.language)
        )

        await state.clear()
        await callback.answer("✅ E'lon saqlandi!")

    except Exception as e:
        error_text = {
            'uz': f"❌ Xatolik yuz berdi: {str(e)}\n\nIltimos, qaytadan urinib ko'ring.",
            'ru': f"❌ Произошла ошибка: {str(e)}\n\nПожалуйста, попробуйте снова.",
            'en': f"❌ An error occurred: {str(e)}\n\nPlease try again."
        }
        await callback.answer(error_text.get(user.language, error_text['uz']), show_alert=True)
        print(f"E'lon yaratish xatosi: {e}")

@router.callback_query(F.data == "confirm_edit")
async def confirm_edit(callback: CallbackQuery, state: FSMContext):
    """E'lonni o'zgartirish"""
    user = await sync_to_async(TelegramUser.objects.get)(telegram_id=callback.from_user.id)

    edit_text = {
        'uz': """✏️ Nimani o'zgartirmoqchisiz?

Iltimos, qaytadan e'lon yaratishni boshlang: /start""",
        'ru': """✏️ Что вы хотите изменить?

Пожалуйста, начните создание объявления заново: /start""",
        'en': """✏️ What would you like to change?

Please start creating the announcement again: /start"""
    }

    await callback.message.edit_text(edit_text.get(user.language, edit_text['uz']))
    await state.clear()
    await callback.answer()


@router.callback_query(F.data == "confirm_cancel")
async def confirm_cancel(callback: CallbackQuery, state: FSMContext):
    """E'lonni bekor qilish"""
    user = await sync_to_async(TelegramUser.objects.get)(telegram_id=callback.from_user.id)

    cancel_text = {
        'uz': "❌ E'lon bekor qilindi.",
        'ru': "❌ Объявление отменено.",
        'en': "❌ Announcement cancelled."
    }

    await callback.message.edit_text(cancel_text.get(user.language, cancel_text['uz']))
    await callback.message.answer(
        "Asosiy menyu:",
        reply_markup=get_main_menu_keyboard(user.role, user.language)
    )
    await state.clear()
    await callback.answer()


# ORQAGA QAYTISH
@router.callback_query(F.data == "back_to_regions")
async def back_to_regions(callback: CallbackQuery, state: FSMContext):
    """Viloyatlar ro'yxatiga qaytish"""
    user = await sync_to_async(TelegramUser.objects.get)(telegram_id=callback.from_user.id)
    current_state = await state.get_state()

    if current_state == AnnouncementStates.choosing_from_district.state:
        text = get_text('choose_from_region', user.language)
        await state.set_state(AnnouncementStates.choosing_from_region)
    else:
        text = get_text('choose_to_region', user.language)
        await state.set_state(AnnouncementStates.choosing_to_region)

    keyboard = await get_regions_keyboard()
    await callback.message.edit_text(text, reply_markup=keyboard)
    await callback.answer()