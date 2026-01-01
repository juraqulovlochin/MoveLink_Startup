from aiogram.types import ReplyKeyboardMarkup, KeyboardButton


def get_phone_keyboard(language='uz'):
    """Telefon raqam yuborish tugmasi"""
    texts = {
        'uz': '📱 Telefon raqamni yuborish',
        'ru': '📱 Отправить номер телефона',
        'en': '📱 Send phone number'
    }

    keyboard = ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text=texts.get(language, texts['uz']), request_contact=True)]
        ],
        resize_keyboard=True,
        one_time_keyboard=True
    )
    return keyboard



def get_main_menu_keyboard(role, language='uz'):
    """Asosiy menyu"""
    texts = {
        'uz': {
            'create_announcement': '➕ E\'lon yaratish',
            'my_announcements': '📋 Mening e\'lonlarim',
            'search': '🔍 Qidirish',
            'settings': '⚙️ Sozlamalar',
            'change_role': '🔄 Rolni o\'zgartirish',
            'channel': '📢 Kanalga o\'tish'
        },
        'ru': {
            'create_announcement': '➕ Создать объявление',
            'my_announcements': '📋 Мои объявления',
            'search': '🔍 Поиск',
            'settings': '⚙️ Настройки',
            'change_role': '🔄 Изменить роль',
            'channel': '📢 Перейти в канал'
        },
        'en': {
            'create_announcement': '➕ Create announcement',
            'my_announcements': '📋 My announcements',
            'search': '🔍 Search',
            'settings': '⚙️ Settings',
            'change_role': '🔄 Change role',
            'channel': '📢 Go to channel'
        }
    }

    lang_texts = texts.get(language, texts['uz'])

    keyboard = ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text=lang_texts['create_announcement'])],
            [
                KeyboardButton(text=lang_texts['my_announcements']),
                KeyboardButton(text=lang_texts['search'])
            ],
            [
                KeyboardButton(text=lang_texts['settings']),
                KeyboardButton(text=lang_texts['change_role'])
            ],
            [KeyboardButton(text=lang_texts['channel'])]
        ],
        resize_keyboard=True
    )
    return keyboard


def remove_keyboard():
    """Klaviaturani olib tashlash"""
    from aiogram.types import ReplyKeyboardRemove
    return ReplyKeyboardRemove()