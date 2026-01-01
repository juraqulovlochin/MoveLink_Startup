from django.core.management.base import BaseCommand
from announcements.models import Region, District, City


class Command(BaseCommand):
    help = 'Shahar va tumanlar ma\'lumotlarini yuklash'

    def handle(self, *args, **kwargs):
        self.stdout.write('Shaharlar yuklanmoqda...')
        self.load_cities()

        self.stdout.write('Viloyatlar yuklanmoqda...')
        self.load_regions()

        self.stdout.write('Tumanlar yuklanmoqda...')
        self.load_districts()

        self.stdout.write(self.style.SUCCESS('✅ Barcha ma\'lumotlar muvaffaqiyatli yuklandi!'))

    def load_cities(self):
        """Shaharlararo yo'nalishlar uchun shaharlar"""
        cities = [
            {'name_uz': 'Toshkent', 'name_ru': 'Ташкент', 'name_en': 'Tashkent', 'code': 'tashkent'},
            {'name_uz': 'Nukus', 'name_ru': 'Нукус', 'name_en': 'Nukus', 'code': 'nukus'},
            {'name_uz': 'Andijon', 'name_ru': 'Андижан', 'name_en': 'Andijan', 'code': 'andijan'},
            {'name_uz': 'Buxoro', 'name_ru': 'Бухара', 'name_en': 'Bukhara', 'code': 'bukhara'},
            {'name_uz': 'Farg\'ona', 'name_ru': 'Фергана', 'name_en': 'Fergana', 'code': 'fergana'},
            {'name_uz': 'Jizzax', 'name_ru': 'Джизак', 'name_en': 'Jizzakh', 'code': 'jizzakh'},
            {'name_uz': 'Namangan', 'name_ru': 'Наманган', 'name_en': 'Namangan', 'code': 'namangan'},
            {'name_uz': 'Navoiy', 'name_ru': 'Навои', 'name_en': 'Navoiy', 'code': 'navoiy'},
            {'name_uz': 'Qarshi', 'name_ru': 'Карши', 'name_en': 'Qarshi', 'code': 'qarshi'},
            {'name_uz': 'Samarqand', 'name_ru': 'Самарканд', 'name_en': 'Samarkand', 'code': 'samarkand'},
            {'name_uz': 'Guliston', 'name_ru': 'Гулистан', 'name_en': 'Gulistan', 'code': 'gulistan'},
            {'name_uz': 'Termiz', 'name_ru': 'Термез', 'name_en': 'Termez', 'code': 'termez'},
            {'name_uz': 'Nurafshon', 'name_ru': 'Нурафшан', 'name_en': 'Nurafshan', 'code': 'nurafshan'},
            {'name_uz': 'Urganch', 'name_ru': 'Ургенч', 'name_en': 'Urgench', 'code': 'urgench'},
        ]

        for city_data in cities:
            City.objects.get_or_create(code=city_data['code'], defaults=city_data)

        self.stdout.write(f'  ✓ {len(cities)} ta shahar yuklandi')

    def load_regions(self):
        """Viloyatlar"""
        regions = [
            {'name_uz': 'Andijon', 'name_ru': 'Андижан', 'name_en': 'Andijan', 'code': 'andijan'},
            {'name_uz': 'Buxoro', 'name_ru': 'Бухара', 'name_en': 'Bukhara', 'code': 'bukhara'},
            {'name_uz': 'Farg\'ona', 'name_ru': 'Фергана', 'name_en': 'Fergana', 'code': 'fergana'},
            {'name_uz': 'Jizzax', 'name_ru': 'Джизак', 'name_en': 'Jizzakh', 'code': 'jizzakh'},
            {'name_uz': 'Namangan', 'name_ru': 'Наманган', 'name_en': 'Namangan', 'code': 'namangan'},
            {'name_uz': 'Navoiy', 'name_ru': 'Навои', 'name_en': 'Navoiy', 'code': 'navoiy'},
            {'name_uz': 'Qashqadaryo', 'name_ru': 'Кашкадарья', 'name_en': 'Qashqadaryo', 'code': 'qashqadaryo'},
            {'name_uz': 'Samarqand', 'name_ru': 'Самарканд', 'name_en': 'Samarkand', 'code': 'samarkand'},
            {'name_uz': 'Sirdaryo', 'name_ru': 'Сырдарья', 'name_en': 'Sirdaryo', 'code': 'sirdaryo'},
            {'name_uz': 'Surxondaryo', 'name_ru': 'Сурхандарья', 'name_en': 'Surxondaryo', 'code': 'surxondaryo'},
            {'name_uz': 'Toshkent viloyati', 'name_ru': 'Ташкентская область', 'name_en': 'Tashkent Region',
             'code': 'tashkent_region'},
            {'name_uz': 'Xorazm', 'name_ru': 'Хорезм', 'name_en': 'Khorezm', 'code': 'khorezm'},
        ]

        for region_data in regions:
            Region.objects.get_or_create(code=region_data['code'], defaults=region_data)

        self.stdout.write(f'  ✓ {len(regions)} ta viloyat yuklandi')

    def load_districts(self):
        """Tumanlar"""
        districts_data = {
            'andijan': ['Asaka', 'Xo\'jaobod', 'Shahrixon', 'Baliqchi', 'Paxtaobod', 'Bo\'z', 'Qo\'rg\'ontepa',
                        'Marhamat', 'Ulug\'nor', 'Buloqboshi'],
            'bukhara': ['Kogon', 'G\'ijduvon', 'Qorako\'l', 'Qorovulbozor', 'Romitan', 'Shofirkon', 'Vobkent'],
            'fergana': ['Qo\'qon', 'Marg\'ilon', 'Quvasoy', 'Oltiariq', 'Beshariq', 'Bog\'dod', 'Uchko\'prik',
                        'Toshloq', 'Rishton', 'Dang\'ara', 'So\'x'],
            'jizzakh': ['G\'allaorol', 'Paxtakor', 'Dashtobod', 'Do\'stlik', 'Zomin', 'Forish'],
            'namangan': ['Chortoq', 'Chust', 'Uchqo\'rg\'on', 'Kosonsoy', 'Pop', 'To\'raqo\'rg\'on', 'Yangiqo\'rg\'on'],
            'navoiy': ['Zarafshon', 'Qiziltepa', 'Karmana', 'Nurota', 'Uchquduq', 'Konimex'],
            'qashqadaryo': ['Shahrisabz', 'Kitob', 'Yakkabog\'', 'Koson', 'Muborak', 'Nishon', 'Kasbi', 'Chiroqchi'],
            'samarkand': ['Kattaqo\'rg\'on', 'Bulung\'ur', 'Oqdaryo', 'Urgut', 'Jomboy', 'Ishtixon', 'Payariq',
                          'Nurobod', 'Pastdarg\'om'],
            'sirdaryo': ['Yangiyer', 'Shirin', 'Boyovut', 'Mirzaobod'],
            'surxondaryo': ['Denov', 'Sherobod', 'Jarqo\'rg\'on', 'Qumqo\'rg\'on', 'Angor', 'Muzrabot', 'Sho\'rchi',
                            'Sariosiyo', 'Boysun'],
            'tashkent_region': ['Chirchiq', 'Angren', 'Olmaliq', 'Bekobod', 'O\'rta Chirchiq', 'Yangiyo\'l', 'Qibray',
                                'Bo\'ka', 'Piskent', 'Parkent', 'Ohangaron'],
            'khorezm': ['Xiva', 'Pitnak', 'Shovot', 'Gurlan', 'Yangibozor', 'Xonqa'],
        }

        total_districts = 0
        for region_code, districts in districts_data.items():
            try:
                region = Region.objects.get(code=region_code)
                for district_name in districts:
                    District.objects.get_or_create(
                        region=region,
                        name_uz=district_name,
                        defaults={
                            'name_ru': district_name,
                            'name_en': district_name,
                            'code': f"{region_code}_{district_name.lower().replace(' ', '_').replace('\'', '')}"
                        }
                    )
                    total_districts += 1
            except Region.DoesNotExist:
                self.stdout.write(self.style.WARNING(f'  ⚠ Viloyat topilmadi: {region_code}'))

        self.stdout.write(f'  ✓ {total_districts} ta tuman yuklandi')