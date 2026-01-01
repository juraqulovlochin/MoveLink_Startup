from aiogram import Router, F
from aiogram.filters import CommandStart
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
from asgiref.sync import sync_to_async

from bot.keyboards.inline import get_language_keyboard, get_role_keyboard
from bot.keyboards.reply import get_phone_keyboard, get_main_menu_keyboard
from bot.utils.states import RegistrationStates
from bot.utils.texts import get_text
from core.models import TelegramUser, DriverProfile

router = Router()


@router.message(CommandStart())
async def cmd_start(message: Message, state: FSMContext):
    """Start komandasi"""
    # Foydalanuvchini tekshirish
    user = await sync_to_async(TelegramUser.objects.filter(telegram_id=message.from_user.id).first)()

    if user:
        # Agar foydalanuvchi ro'yxatdan o'tgan bo'lsa
        text = get_text('start', user.language)
        await message.answer(
            f"👋 Xush kelibsiz, {user.full_name}!\n\n"
            f"Asosiy menyudan kerakli bo'limni tanlang:",
            reply_markup=get_main_menu_keyboard(user.role, user.language)
        )
    else:
        # Yangi foydalanuvchi
        text = get_text('start', 'uz')
        await message.answer(text, reply_markup=get_language_keyboard())
        await state.set_state(RegistrationStates.choosing_language)


@router.callback_query(F.data.startswith("lang_"))
async def process_language(callback: CallbackQuery, state: FSMContext):
    """Til tanlash"""
    language = callback.data.split("_")[1]

    # State ga saqlash
    await state.update_data(language=language)

    # Rol tanlashga o'tish
    text = get_text('choose_role', language)
    await callback.message.edit_text(text, reply_markup=get_role_keyboard(language))
    await state.set_state(RegistrationStates.choosing_role)
    await callback.answer()


@router.callback_query(F.data.startswith("role_"))
async def process_role(callback: CallbackQuery, state: FSMContext):
    """Rol tanlash"""
    role = callback.data.split("_")[1]

    # State ga saqlash
    await state.update_data(role=role)

    # Til olish
    data = await state.get_data()
    language = data.get('language', 'uz')

    # Ism so'rash
    text = get_text('enter_name', language)
    await callback.message.edit_text(text)
    await state.set_state(RegistrationStates.entering_name)
    await callback.answer()


@router.message(RegistrationStates.entering_name)
async def process_name(message: Message, state: FSMContext):
    """Ism kiritish"""
    name = message.text.strip()

    data = await state.get_data()
    language = data.get('language', 'uz')

    # Validatsiya
    if len(name) < 3:
        await message.answer(get_text('invalid_name', language))
        return

    # Saqlash
    await state.update_data(full_name=name)

    # Telefon so'rash
    text = get_text('enter_phone', language)
    await message.answer(text, reply_markup=get_phone_keyboard(language))
    await state.set_state(RegistrationStates.entering_phone)


@router.message(RegistrationStates.entering_phone, F.contact)
async def process_phone(message: Message, state: FSMContext):
    """Telefon raqam qabul qilish"""
    phone = message.contact.phone_number

    # Saqlash
    await state.update_data(phone_number=phone)

    data = await state.get_data()
    language = data.get('language', 'uz')
    role = data.get('role')

    if role == 'driver':
        # Haydovchi uchun mashina rusumini so'rash
        text = get_text('enter_car_model', language)
        await message.answer(text)
        await state.set_state(RegistrationStates.entering_car_model)
    else:
        # Yo'lovchi uchun ro'yxatdan o'tishni tugatish
        await finish_registration(message, state, data)


@router.message(RegistrationStates.entering_car_model)
async def process_car_model(message: Message, state: FSMContext):
    """Mashina rusumini qabul qilish"""
    car_model = message.text.strip()

    data = await state.get_data()
    language = data.get('language', 'uz')

    if len(car_model) < 2:
        await message.answer("❌ Iltimos, to'g'ri mashina rusumini kiriting.")
        return

    # Saqlash
    await state.update_data(car_model=car_model)

    # Ro'yxatdan o'tishni tugatish
    data = await state.get_data()
    await finish_registration(message, state, data)


async def finish_registration(message: Message, state: FSMContext, data: dict):
    """Ro'yxatdan o'tishni tugatish"""
    language = data.get('language', 'uz')
    role = data.get('role')
    full_name = data.get('full_name')
    phone_number = data.get('phone_number')
    car_model = data.get('car_model')

    # Foydalanuvchi mavjudligini tekshirish
    user = await sync_to_async(TelegramUser.objects.filter(telegram_id=message.from_user.id).first)()

    if user:
        # Foydalanuvchi mavjud - ma'lumotlarini yangilash
        user.username = message.from_user.username
        user.full_name = full_name
        user.phone_number = phone_number
        user.language = language
        user.role = role
        await sync_to_async(user.save)()
    else:
        # Yangi foydalanuvchi yaratish
        user = await sync_to_async(TelegramUser.objects.create)(
            telegram_id=message.from_user.id,
            username=message.from_user.username,
            full_name=full_name,
            phone_number=phone_number,
            language=language,
            role=role
        )

    # Agar haydovchi bo'lsa, profil yaratish/yangilash
    if role == 'driver':
        driver_profile = await sync_to_async(
            DriverProfile.objects.filter(user=user).first
        )()

        if driver_profile:
            # Mavjud profilni yangilash
            driver_profile.car_model = car_model
            await sync_to_async(driver_profile.save)()
        else:
            # Yangi profil yaratish
            await sync_to_async(DriverProfile.objects.create)(
                user=user,
                car_model=car_model
            )

        text = get_text('registration_complete_driver', language,
                        name=full_name, phone=phone_number, car_model=car_model)
    else:
        text = get_text('registration_complete_passenger', language,
                        name=full_name, phone=phone_number)

    # Tugatish
    await message.answer(
        text,
        reply_markup=get_main_menu_keyboard(role, language)
    )
    await state.clear()