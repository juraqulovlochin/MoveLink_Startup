"""Bot uchun barcha matnlar"""

TEXTS = {
    'uz': {
        'start': """👋 Assalomu alaykum!

🚗 <b>MoveLink</b> botiga xush kelibsiz!

Bu bot yordamida safaringizni aniq vaqtga rejalashtirish, haydovchilar va yo'lovchilarni topish mumkin.

Iltimos, tilni tanlang:""",

        'choose_role': """Iltimos, rolingizni tanlang:

🚗 <b>Haydovchi</b> - Yo'lovchilarni topish
👤 <b>Yo'lovchi</b> - Taksi topish""",

        'enter_name': "Iltimos, ism-familiyangizni kiriting:",

        'enter_phone': "Telefon raqamingizni yuboring:",

        'enter_car_model': "Mashinangizning rusumini (modelini) kiriting:\n\n<i>Masalan: Chevrolet Cobalt</i>",

        'registration_complete_driver': """✅ Ro'yxatdan o'tish muvaffaqiyatli yakunlandi!

👤 Ism: {name}
📱 Telefon: {phone}
🚗 Mashina: {car_model}
🎭 Rol: Haydovchi

Endi siz e'lon yaratishingiz mumkin!""",

        'registration_complete_passenger': """✅ Ro'yxatdan o'tish muvaffaqiyatli yakunlandi!

👤 Ism: {name}
📱 Telefon: {phone}
🎭 Rol: Yo'lovchi

Endi siz e'lon yaratishingiz mumkin!""",

        'invalid_name': "❌ Iltimos, to'g'ri ism-familiya kiriting (kamida 3 ta harf).",

        'invalid_phone': "❌ Iltimos, telefon raqamingizni tugma orqali yuboring.",
        'choose_route_type': """Qaysi yo'nalishda harakatlanmoqchisiz?

🏙️ <b>Shaharlararo</b> - Viloyat markazlari o'rtasida
🏘️ <b>Tumanlararo</b> - Tumanlar o'rtasida""",

        'choose_from_city': "📍 Safarni qayerdan boshlaysiz?",

        'choose_to_city': "🎯 Qayerga ketyapsiz?",

        'choose_from_region': "📍 Qaysi viloyatdan yo'lga chiqasiz?",

        'choose_from_district': "📍 Qaysi tumandan yo'lga chiqasiz?",

        'choose_to_region': "🎯 Qaysi viloyatga borasiz?",

        'choose_to_district': "🎯 Qaysi tumanga borasiz?",

        'choose_date': "📅 Sanani tanlang:",

        'enter_time': """🕐 Yo'lga chiqish vaqtini kiriting:

<i>Masalan: 10:00 yoki 14:30</i>

Yoki o'tkazib yuborish uchun <b>/skip</b> ni bosing.""",

        'enter_seats': "💺 Necha kishi uchun joy bor?\n\nSonni tanlang:",

        'enter_price': """💵 1 kishi uchun yo'l haqi qancha?

<i>Masalan: 50000 yoki 70000</i>

Yoki o'tkazib yuborish uchun <b>/skip</b> ni bosing.""",

        'enter_description': """📝 Qo'shimcha izoh yozing:

<i>Masalan: Oilalarga qulay, bagaj bor, va h.k.</i>

Yoki o'tkazib yuborish uchun <b>/skip</b> ni bosing.""",

        'announcement_preview': """📋 <b>Sizning e'loningiz:</b>

👤 Ism: {name}
📱 Telefon: {phone}
🎭 Rol: {role}

📍 Qayerdan: {from_location}
🎯 Qayerga: {to_location}
📅 Sana: {date}
🕐 Vaqt: {time}
💺 Joy: {seats} kishi
💵 Narx: {price}

📝 Izoh: {description}

E'loningizni tasdiqlaysizmi?""",

        'invalid_time': "❌ Noto'g'ri vaqt formati. Iltimos, 10:00 formatida kiriting.",

        'invalid_price': "❌ Noto'g'ri narx. Iltimos, faqat raqam kiriting (masalan: 50000).",

        'same_location': "❌ Boshlanish va tugash joylari bir xil bo'lmasligi kerak!",
    },


    'ru': {
        'start': """👋 Здравствуйте!

🚗 Добро пожаловать в бот <b>MoveLink</b>!

С помощью этого бота вы можете планировать поездки, находить водителей и пассажиров.

Пожалуйста, выберите язык:""",

        'choose_role': """Пожалуйста, выберите вашу роль:

🚗 <b>Водитель</b> - Искать пассажиров
👤 <b>Пассажир</b> - Искать такси""",

        'enter_name': "Пожалуйста, введите ваше имя и фамилию:",

        'enter_phone': "Отправьте ваш номер телефона:",

        'enter_car_model': "Введите марку вашего автомобиля:\n\n<i>Например: Chevrolet Cobalt</i>",

        'registration_complete_driver': """✅ Регистрация успешно завершена!

👤 Имя: {name}
📱 Телефон: {phone}
🚗 Автомобиль: {car_model}
🎭 Роль: Водитель

Теперь вы можете создать объявление!""",

        'registration_complete_passenger': """✅ Регистрация успешно завершена!

👤 Имя: {name}
📱 Телефон: {phone}
🎭 Роль: Пассажир

Теперь вы можете создать объявление!""",

        'invalid_name': "❌ Пожалуйста, введите правильное имя (минимум 3 буквы).",

        'invalid_phone': "❌ Пожалуйста, отправьте номер телефона через кнопку.",
        'choose_route_type': """В каком направлении вы едете?

    🏙️ <b>Между городами</b> - Между областными центрами
    🏘️ <b>Между районами</b> - Между районами""",

        'choose_from_city': "📍 Откуда начинаете поездку?",

        'choose_to_city': "🎯 Куда едете?",

        'choose_from_region': "📍 Из какой области выезжаете?",

        'choose_from_district': "📍 Из какого района выезжаете?",

        'choose_to_region': "🎯 В какую область едете?",

        'choose_to_district': "🎯 В какой район едете?",

        'choose_date': "📅 Выберите дату:",

        'enter_time': """🕐 Введите время выезда:

    <i>Например: 10:00 или 14:30</i>

    Или пропустите: <b>/skip</b>""",

        'enter_seats': "💺 Сколько мест?\n\nВыберите число:",

        'enter_price': """💵 Стоимость для 1 человека?

    <i>Например: 50000 или 70000</i>

    Или пропустите: <b>/skip</b>""",

        'enter_description': """📝 Добавьте описание:

    <i>Например: Подходит для семей, есть багаж и т.д.</i>

    Или пропустите: <b>/skip</b>""",

        'announcement_preview': """📋 <b>Ваше объявление:</b>

    👤 Имя: {name}
    📱 Телефон: {phone}
    🎭 Роль: {role}

    📍 Откуда: {from_location}
    🎯 Куда: {to_location}
    📅 Дата: {date}
    🕐 Время: {time}
    💺 Мест: {seats} чел.
    💵 Цена: {price}

    📝 Описание: {description}

    Подтверждаете объявление?""",

        'invalid_time': "❌ Неверный формат времени. Введите в формате 10:00.",

        'invalid_price': "❌ Неверная цена. Введите только число (например: 50000).",

        'same_location': "❌ Начальная и конечная точки не могут совпадать!",
    },

    'en': {
        'start': """👋 Hello!

🚗 Welcome to <b>MoveLink</b> bot!

With this bot you can plan trips, find drivers and passengers.

Please select language:""",

        'choose_role': """Please select your role:

🚗 <b>Driver</b> - Find passengers
👤 <b>Passenger</b> - Find taxi""",

        'enter_name': "Please enter your full name:",

        'enter_phone': "Send your phone number:",

        'enter_car_model': "Enter your car model:\n\n<i>Example: Chevrolet Cobalt</i>",

        'registration_complete_driver': """✅ Registration completed successfully!

👤 Name: {name}
📱 Phone: {phone}
🚗 Car: {car_model}
🎭 Role: Driver

Now you can create an announcement!""",

        'registration_complete_passenger': """✅ Registration completed successfully!

👤 Name: {name}
📱 Phone: {phone}
🎭 Role: Passenger

Now you can create an announcement!""",

        'invalid_name': "❌ Please enter a valid name (minimum 3 letters).",

        'invalid_phone': "❌ Please send your phone number using the button.",
        'choose_route_type': """Which direction are you traveling?

🏙️ <b>Intercity</b> - Between regional centers
🏘️ <b>Between districts</b> - Between districts""",

        'choose_from_city': "📍 Where do you start your trip?",

        'choose_to_city': "🎯 Where are you going?",

        'choose_from_region': "📍 Which region are you leaving from?",

        'choose_from_district': "📍 Which district are you leaving from?",

        'choose_to_region': "🎯 Which region are you going to?",

        'choose_to_district': "🎯 Which district are you going to?",

        'choose_date': "📅 Choose date:",

        'enter_time': """🕐 Enter departure time:

<i>Example: 10:00 or 14:30</i>

Or skip: <b>/skip</b>""",

        'enter_seats': "💺 How many seats?\n\nSelect number:",

        'enter_price': """💵 Price per person?

<i>Example: 50000 or 70000</i>

Or skip: <b>/skip</b>""",

        'enter_description': """📝 Add description:

<i>Example: Family friendly, luggage available, etc.</i>

Or skip: <b>/skip</b>""",

        'announcement_preview': """📋 <b>Your announcement:</b>

👤 Name: {name}
📱 Phone: {phone}
🎭 Role: {role}

📍 From: {from_location}
🎯 To: {to_location}
📅 Date: {date}
🕐 Time: {time}
💺 Seats: {seats} people
💵 Price: {price}

📝 Description: {description}

Confirm announcement?""",

        'invalid_time': "❌ Invalid time format. Please enter in 10:00 format.",

        'invalid_price': "❌ Invalid price. Please enter numbers only (e.g., 50000).",

        'same_location': "❌ Start and end locations cannot be the same!",

    }
}


def get_text(key, language='uz', **kwargs):
    """Matnni olish"""
    text = TEXTS.get(language, TEXTS['uz']).get(key, '')
    if kwargs:
        text = text.format(**kwargs)
    return text