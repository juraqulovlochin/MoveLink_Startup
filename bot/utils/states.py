from aiogram.fsm.state import State, StatesGroup


class RegistrationStates(StatesGroup):
    """Ro'yxatdan o'tish holatlari"""
    choosing_language = State()
    choosing_role = State()
    entering_name = State()
    entering_phone = State()
    entering_car_model = State()


class AnnouncementStates(StatesGroup):
    """E'lon yaratish holatlari"""
    choosing_route_type = State()

    # Shaharlararo
    choosing_from_city = State()
    choosing_to_city = State()

    # Tumanlararo
    choosing_from_region = State()
    choosing_from_district = State()
    choosing_to_region = State()
    choosing_to_district = State()

    # Umumiy
    choosing_date = State()
    entering_time = State()
    entering_seats = State()
    entering_price = State()
    entering_description = State()

    # Tasdiqlash
    confirming_announcement = State()


class EditAnnouncementStates(StatesGroup):
    """E'lonni tahrirlash holatlari - ALOHIDA!"""
    choosing_field = State()
    editing_date = State()
    editing_time = State()
    editing_seats = State()
    editing_price = State()
    editing_description = State()




class SettingsStates(StatesGroup):
    """Sozlamalar holatlari - ALOHIDA!"""
    choosing_setting = State()
    changing_name = State()
    changing_phone = State()
    changing_language = State()


class RoleChangeStates(StatesGroup):
    """Rol o'zgartirish holatlari - ALOHIDA!"""
    choosing_new_role = State()
    entering_car_for_driver = State()


class SearchStates(StatesGroup):
    """Qidirish holatlari"""
    viewing_results = State()