from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
from asgiref.sync import sync_to_async

from bot.keyboards.inline import get_language_keyboard
from bot.keyboards.reply import get_main_menu_keyboard, get_phone_keyboard
from bot.utils.states import SettingsStates, RoleChangeStates
from bot.utils.texts import get_text
from core.models import TelegramUser, DriverProfile

router = Router()


@router.message(F.text.in_(['⚙️ Sozlamalar', '⚙️ Настройки', '⚙️ Settings']))
async def show_settings(message: Message, state: FSMContext):
    """Sozlamalar menyusi"""
    # State ni tozalash
    await state.clear()

    user = await sync_to_async(TelegramUser.objects.get)(telegram_id=message.from_user.id)

    # Foydalanuvchi ma'lumotlari
    role_text = '🚗 Haydovchi' if user.role == 'driver' else '👤 Yo\'lovchi'

    car_info = ""
    if user.role == 'driver':
        try:
            driver_profile = await sync_to_async(lambda: user.driver_profile)()
            car_info = f"\n🚗 Mashina: {driver_profile.car_model}"
        except:
            pass

    # E'lonlar statistikasi
    announcements_count = await sync_to_async(
        user.announcements.filter(status='active').count
    )()

    # Til nomi
    language_names = {
        'uz': "🇺🇿 O'zbekcha",
        'ru': '🇷🇺 Русский',
        'en': '🇬🇧 English'
    }
    language_display = language_names.get(user.language, user.language)

    text = {
        'uz': f"""⚙️ <b>Sozlamalar</b>

👤 Ism: {user.full_name}
📱 Telefon: {user.phone_number}
🎭 Rol: {role_text}{car_info}
🌐 Til: {language_display}

📋 Faol e'lonlar: {announcements_count} ta

Nimani o'zgartirmoqchisiz?""",
        'ru': f"""⚙️ <b>Настройки</b>

👤 Имя: {user.full_name}
📱 Телефон: {user.phone_number}
🎭 Роль: {role_text}{car_info}
🌐 Язык: {language_display}

📋 Активных объявлений: {announcements_count}

Что вы хотите изменить?""",
        'en': f"""⚙️ <b>Settings</b>

👤 Name: {user.full_name}
📱 Phone: {user.phone_number}
🎭 Role: {role_text}{car_info}
🌐 Language: {language_display}

📋 Active announcements: {announcements_count}

What would you like to change?"""
    }

    # Tugmalar
    from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

    buttons_text = {
        'uz': {
            'name': '👤 Ismni o\'zgartirish',
            'phone': '📱 Telefon o\'zgartirish',
            'language': '🌐 Tilni o\'zgartirish',
            'role': '🔄 Rolni o\'zgartirish'
        },
        'ru': {
            'name': '👤 Изменить имя',
            'phone': '📱 Изменить телефон',
            'language': '🌐 Изменить язык',
            'role': '🔄 Изменить роль'
        },
        'en': {
            'name': '👤 Change name',
            'phone': '📱 Change phone',
            'language': '🌐 Change language',
            'role': '🔄 Change role'
        }
    }

    lang_buttons = buttons_text.get(user.language, buttons_text['uz'])

    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(
                text=lang_buttons['name'],
                callback_data="setting_name"
            )
        ],
        [
            InlineKeyboardButton(
                text=lang_buttons['phone'],
                callback_data="setting_phone"
            )
        ],
        [
            InlineKeyboardButton(
                text=lang_buttons['language'],
                callback_data="setting_language"
            )
        ]#,
        # [
        #     InlineKeyboardButton(
        #         text=lang_buttons['role'],
        #         callback_data="setting_role"
        #     )
        # ]
    ])

    await message.answer(text.get(user.language, text['uz']), reply_markup=keyboard)


# ISM O'ZGARTIRISH
@router.callback_query(F.data == "setting_name")
async def change_name_start(callback: CallbackQuery, state: FSMContext):
    """Ismni o'zgartirish boshlash"""
    await state.clear()  # Avval tozalash

    user = await sync_to_async(TelegramUser.objects.get)(telegram_id=callback.from_user.id)

    text = {
        'uz': f"""👤 <b>Ismni o'zgartirish</b>

Hozirgi ism: <b>{user.full_name}</b>

Yangi ismingizni kiriting:""",
        'ru': f"""👤 <b>Изменить имя</b>

Текущее имя: <b>{user.full_name}</b>

Введите новое имя:""",
        'en': f"""👤 <b>Change name</b>

Current name: <b>{user.full_name}</b>

Enter new name:"""
    }

    await callback.message.edit_text(text.get(user.language, text['uz']))
    await state.set_state(SettingsStates.changing_name)  # ALOHIDA STATE
    await callback.answer()


@router.message(SettingsStates.changing_name)  # FAQAT SHU STATE
async def process_name_change(message: Message, state: FSMContext):
    """Yangi ismni qabul qilish"""
    new_name = message.text.strip()
    user = await sync_to_async(TelegramUser.objects.get)(telegram_id=message.from_user.id)

    if len(new_name) < 3:
        await message.answer(get_text('invalid_name', user.language))
        return

    # Ismni yangilash
    user.full_name = new_name
    await sync_to_async(user.save)()

    success_text = {
        'uz': f"✅ Ism muvaffaqiyatli o'zgartirildi!\n\nYangi ism: <b>{new_name}</b>",
        'ru': f"✅ Имя успешно изменено!\n\nНовое имя: <b>{new_name}</b>",
        'en': f"✅ Name changed successfully!\n\nNew name: <b>{new_name}</b>"
    }

    await message.answer(
        success_text.get(user.language, success_text['uz']),
        reply_markup=get_main_menu_keyboard(user.role, user.language)
    )
    await state.clear()


# TELEFON O'ZGARTIRISH
@router.callback_query(F.data == "setting_phone")
async def change_phone_start(callback: CallbackQuery, state: FSMContext):
    """Telefonni o'zgartirish boshlash"""
    await state.clear()

    user = await sync_to_async(TelegramUser.objects.get)(telegram_id=callback.from_user.id)

    text = {
        'uz': f"""📱 <b>Telefonni o'zgartirish</b>

Hozirgi telefon: <b>{user.phone_number}</b>

Yangi telefon raqamingizni yuboring:""",
        'ru': f"""📱 <b>Изменить телефон</b>

Текущий телефон: <b>{user.phone_number}</b>

Отправьте новый номер телефона:""",
        'en': f"""📱 <b>Change phone</b>

Current phone: <b>{user.phone_number}</b>

Send new phone number:"""
    }

    await callback.message.edit_text(text.get(user.language, text['uz']))
    await callback.message.answer(
        "Telefon raqamni yuboring:",
        reply_markup=get_phone_keyboard(user.language)
    )
    await state.set_state(SettingsStates.changing_phone)
    await callback.answer()


@router.message(SettingsStates.changing_phone, F.contact)
async def process_phone_change(message: Message, state: FSMContext):
    """Yangi telefonni qabul qilish"""
    new_phone = message.contact.phone_number
    user = await sync_to_async(TelegramUser.objects.get)(telegram_id=message.from_user.id)

    # Telefonni yangilash
    user.phone_number = new_phone
    await sync_to_async(user.save)()

    success_text = {
        'uz': f"✅ Telefon muvaffaqiyatli o'zgartirildi!\n\nYangi telefon: <b>{new_phone}</b>",
        'ru': f"✅ Телефон успешно изменен!\n\nНовый телефон: <b>{new_phone}</b>",
        'en': f"✅ Phone changed successfully!\n\nNew phone: <b>{new_phone}</b>"
    }

    await message.answer(
        success_text.get(user.language, success_text['uz']),
        reply_markup=get_main_menu_keyboard(user.role, user.language)
    )
    await state.clear()


# TIL O'ZGARTIRISH
@router.callback_query(F.data == "setting_language")
async def change_language_start(callback: CallbackQuery, state: FSMContext):
    """Tilni o'zgartirish boshlash"""
    await state.clear()

    user = await sync_to_async(TelegramUser.objects.get)(telegram_id=callback.from_user.id)

    language_names = {
        'uz': "🇺🇿 O'zbekcha",
        'ru': '🇷🇺 Русский',
        'en': '🇬🇧 English'
    }
    current_language = language_names.get(user.language, user.language)

    text = {
        'uz': f"""🌐 <b>Tilni o'zgartirish</b>

Hozirgi til: <b>{current_language}</b>

Yangi tilni tanlang:""",
        'ru': f"""🌐 <b>Изменить язык</b>

Текущий язык: <b>{current_language}</b>

Выберите новый язык:""",
        'en': f"""🌐 <b>Change language</b>

Current language: <b>{current_language}</b>

Select new language:"""
    }

    # YANGI KEYBOARD - callback o'zgardi
    from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="🇺🇿 O'zbekcha", callback_data="setlang_uz"),  # O'ZGARDI!
            InlineKeyboardButton(text="🇷🇺 Русский", callback_data="setlang_ru"),  # O'ZGARDI!
        ],
        [
            InlineKeyboardButton(text="🇬🇧 English", callback_data="setlang_en"),  # O'ZGARDI!
        ]
    ])

    await callback.message.edit_text(
        text.get(user.language, text['uz']),
        reply_markup=keyboard
    )
    await state.set_state(SettingsStates.changing_language)
    await callback.answer()


@router.callback_query(F.data.startswith("setlang_"), SettingsStates.changing_language)  # O'ZGARDI!
async def process_language_change(callback: CallbackQuery, state: FSMContext):
    """Yangi tilni qabul qilish"""
    new_language = callback.data.split("_")[1]  # setlang_uz -> uz
    user = await sync_to_async(TelegramUser.objects.get)(telegram_id=callback.from_user.id)

    # Tilni yangilash
    user.language = new_language
    await sync_to_async(user.save)()

    success_text = {
        'uz': "✅ Til muvaffaqiyatli o'zgartirildi!",
        'ru': "✅ Язык успешно изменен!",
        'en': "✅ Language changed successfully!"
    }

    await callback.message.edit_text(success_text.get(new_language, success_text['uz']))
    await callback.message.answer(
        "Asosiy menyu:",
        reply_markup=get_main_menu_keyboard(user.role, new_language)
    )
    await state.clear()
    await callback.answer()


@router.callback_query(F.data == "setting_role")
@router.message(F.text.in_(['🔄 Rolni o\'zgartirish', '🔄 Изменить роль', '🔄 Change role']))
async def change_role_start(event, state: FSMContext):
    """Rolni o'zgartirish boshlash"""
    await state.clear()

    if isinstance(event, CallbackQuery):
        user = await sync_to_async(TelegramUser.objects.get)(telegram_id=event.from_user.id)
    else:
        user = await sync_to_async(TelegramUser.objects.get)(telegram_id=event.from_user.id)

    current_role_display = {
        'uz': {'driver': '🚗 Haydovchi', 'passenger': '👤 Yo\'lovchi'},
        'ru': {'driver': '🚗 Водитель', 'passenger': '👤 Пассажир'},
        'en': {'driver': '🚗 Driver', 'passenger': '👤 Passenger'}
    }

    text = {
        'uz': f"""🔄 <b>Rolni o'zgartirish</b>

Hozirgi rol: <b>{current_role_display['uz'][user.role]}</b>

Yangi rolni tanlang:""",
        'ru': f"""🔄 <b>Изменить роль</b>

Текущая роль: <b>{current_role_display['ru'][user.role]}</b>

Выберите новую роль:""",
        'en': f"""🔄 <b>Change role</b>

Current role: <b>{current_role_display['en'][user.role]}</b>

Select new role:"""
    }

    from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
    from bot.keyboards.inline import get_role_keyboard

    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(
                text="🚗 Haydovchi" if user.language == 'uz' else (
                    "🚗 Водитель" if user.language == 'ru' else "🚗 Driver"),
                callback_data="newrole_driver"
            )
        ],
        [
            InlineKeyboardButton(
                text="👤 Yo'lovchi" if user.language == 'uz' else (
                    "👤 Пассажир" if user.language == 'ru' else "👤 Passenger"),
                callback_data="newrole_passenger"
            )
        ]
    ])

    if isinstance(event, CallbackQuery):
        await event.message.edit_text(text.get(user.language, text['uz']), reply_markup=keyboard)
        await event.answer()
    else:
        await event.answer(text.get(user.language, text['uz']), reply_markup=keyboard)

    await state.set_state(RoleChangeStates.choosing_new_role)


@router.callback_query(F.data.startswith("newrole_"), RoleChangeStates.choosing_new_role)
async def process_role_selection(callback: CallbackQuery, state: FSMContext):
    """Yangi rolni tanlash"""
    new_role = callback.data.split("_")[1]
    user = await sync_to_async(TelegramUser.objects.get)(telegram_id=callback.from_user.id)

    # Agar bir xil rol bo'lsa
    if new_role == user.role:
        await callback.answer("⚠️ Siz allaqachon shu roldasiz!", show_alert=True)
        await state.clear()
        return

    # HAYDOVCHIDAN YO'LOVCHIGA - DARHOL O'ZGARTIRISH
    if user.role == 'driver' and new_role == 'passenger':
        user.role = 'passenger'
        await sync_to_async(user.save)()

        success_text = {
            'uz': "✅ Rol muvaffaqiyatli o'zgartirildi!\n\nYangi rol: <b>👤 Yo'lovchi</b>",
            'ru': "✅ Роль успешно изменена!\n\nНовая роль: <b>👤 Пассажир</b>",
            'en': "✅ Role changed successfully!\n\nNew role: <b>👤 Passenger</b>"
        }

        await callback.message.edit_text(success_text.get(user.language, success_text['uz']))
        await callback.message.answer(
            "Asosiy menyu:",
            reply_markup=get_main_menu_keyboard('passenger', user.language)
        )
        await state.clear()
        await callback.answer()
        return

    # YO'LOVCHIDAN HAYDOVCHIGA - MASHINA SO'RASH
    if user.role == 'passenger' and new_role == 'driver':
        text = {
            'uz': "🚗 Mashinangizning rusumini (modelini) kiriting:\n\n<i>Masalan: Chevrolet Cobalt</i>",
            'ru': "🚗 Введите марку вашего автомобиля:\n\n<i>Например: Chevrolet Cobalt</i>",
            'en': "🚗 Enter your car model:\n\n<i>Example: Chevrolet Cobalt</i>"
        }

        await callback.message.edit_text(text.get(user.language, text['uz']))
        await state.set_state(RoleChangeStates.entering_car_for_driver)
        await callback.answer()


@router.message(RoleChangeStates.entering_car_for_driver)
async def process_car_for_driver_role(message: Message, state: FSMContext):
    """Haydovchi roliga o'tish uchun mashina rusumini qabul qilish"""
    car_model = message.text.strip()
    user = await sync_to_async(TelegramUser.objects.get)(telegram_id=message.from_user.id)

    if len(car_model) < 2:
        await message.answer("❌ Iltimos, to'g'ri mashina rusumini kiriting.")
        return

    # Rolni o'zgartirish
    user.role = 'driver'
    await sync_to_async(user.save)()

    # Profil yaratish yoki yangilash
    driver_profile = await sync_to_async(
        DriverProfile.objects.filter(user=user).first
    )()

    if driver_profile:
        driver_profile.car_model = car_model
        await sync_to_async(driver_profile.save)()
    else:
        await sync_to_async(DriverProfile.objects.create)(
            user=user,
            car_model=car_model
        )

    success_text = {
        'uz': f"✅ Rol muvaffaqiyatli o'zgartirildi!\n\nYangi rol: <b>🚗 Haydovchi</b>\nMashina: <b>{car_model}</b>",
        'ru': f"✅ Роль успешно изменена!\n\nНовая роль: <b>🚗 Водитель</b>\nАвтомобиль: <b>{car_model}</b>",
        'en': f"✅ Role changed successfully!\n\nNew role: <b>🚗 Driver</b>\nCar: <b>{car_model}</b>"
    }

    await message.answer(
        success_text.get(user.language, success_text['uz']),
        reply_markup=get_main_menu_keyboard('driver', user.language)
    )
    await state.clear()