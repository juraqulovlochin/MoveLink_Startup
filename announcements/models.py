from django.db import models
from django.utils import timezone
from core.models import TelegramUser


class Region(models.Model):
    """Viloyatlar"""

    name_uz = models.CharField(max_length=100, verbose_name='Nomi (UZ)')
    name_ru = models.CharField(max_length=100, verbose_name='Nomi (RU)')
    name_en = models.CharField(max_length=100, verbose_name='Nomi (EN)')
    code = models.CharField(max_length=20, unique=True, verbose_name='Kod')

    class Meta:
        verbose_name = 'Viloyat'
        verbose_name_plural = 'Viloyatlar'
        ordering = ['name_uz']

    def __str__(self):
        return self.name_uz


class District(models.Model):
    """Tumanlar"""

    region = models.ForeignKey(Region, on_delete=models.CASCADE, related_name='districts')
    name_uz = models.CharField(max_length=100, verbose_name='Nomi (UZ)')
    name_ru = models.CharField(max_length=100, verbose_name='Nomi (RU)')
    name_en = models.CharField(max_length=100, verbose_name='Nomi (EN)')
    code = models.CharField(max_length=100, verbose_name='Kod')

    class Meta:
        verbose_name = 'Tuman'
        verbose_name_plural = 'Tumanlar'
        ordering = ['name_uz']

    def __str__(self):
        return f"{self.region.name_uz} - {self.name_uz}"


class City(models.Model):
    """Shaharlar (Shaharlararo uchun)"""

    name_uz = models.CharField(max_length=100, verbose_name='Nomi (UZ)')
    name_ru = models.CharField(max_length=100, verbose_name='Nomi (RU)')
    name_en = models.CharField(max_length=100, verbose_name='Nomi (EN)')
    code = models.CharField(max_length=20, unique=True, verbose_name='Kod')
    is_active = models.BooleanField(default=True, verbose_name='Faol')

    class Meta:
        verbose_name = 'Shahar'
        verbose_name_plural = 'Shaharlar'
        ordering = ['name_uz']

    def __str__(self):
        return self.name_uz


class Announcement(models.Model):
    """E'lonlar (Haydovchi va Yo'lovchi)"""

    ROUTE_TYPE_CHOICES = [
        ('intercity', 'Shaharlararo'),
        ('interdistrict', 'Tumanlararo'),
    ]

    STATUS_CHOICES = [
        ('active', 'Faol'),
        ('completed', 'Yakunlangan'),
        ('cancelled', 'Bekor qilingan'),
    ]

    user = models.ForeignKey(TelegramUser, on_delete=models.CASCADE, related_name='announcements')

    route_type = models.CharField(max_length=20, choices=ROUTE_TYPE_CHOICES, verbose_name='Yo\'nalish turi')

    # Shaharlararo uchun
    from_city = models.ForeignKey(City, on_delete=models.SET_NULL, null=True, blank=True,
                                  related_name='departures', verbose_name='Qayerdan (shahar)')
    to_city = models.ForeignKey(City, on_delete=models.SET_NULL, null=True, blank=True,
                                related_name='arrivals', verbose_name='Qayerga (shahar)')

    # Tumanlararo uchun
    from_region = models.ForeignKey(Region, on_delete=models.SET_NULL, null=True, blank=True,
                                    related_name='from_announcements', verbose_name='Qayerdan (viloyat)')
    from_district = models.ForeignKey(District, on_delete=models.SET_NULL, null=True, blank=True,
                                      related_name='from_announcements', verbose_name='Qayerdan (tuman)')
    to_region = models.ForeignKey(Region, on_delete=models.SET_NULL, null=True, blank=True,
                                  related_name='to_announcements', verbose_name='Qayerga (viloyat)')
    to_district = models.ForeignKey(District, on_delete=models.SET_NULL, null=True, blank=True,
                                    related_name='to_announcements', verbose_name='Qayerga (tuman)')

    # Sana va vaqt
    departure_date = models.DateField(verbose_name='Yo\'lga chiqish sanasi')
    departure_time = models.TimeField(null=True, blank=True, verbose_name='Yo\'lga chiqish vaqti')

    # E'lon ma'lumotlari
    seats_available = models.IntegerField(verbose_name='Bo\'sh o\'rindiqlar soni')
    price_per_person = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True,
                                           verbose_name='1 kishi uchun narx')
    description = models.TextField(null=True, blank=True, verbose_name='Qo\'shimcha izoh')

    # Status
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='active', verbose_name='Holat')

    # Channel post
    channel_message_id = models.BigIntegerField(null=True, blank=True, verbose_name='Kanal post ID')

    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Yaratilgan vaqt')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='Yangilangan vaqt')

    class Meta:
        verbose_name = 'E\'lon'
        verbose_name_plural = 'E\'lonlar'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['departure_date', 'status']),
            models.Index(fields=['user', 'status']),
        ]

    def __str__(self):
        if self.route_type == 'intercity':
            return f"{self.from_city} → {self.to_city} ({self.departure_date})"
        else:
            return f"{self.from_district} → {self.to_district} ({self.departure_date})"

    def get_route_display(self):
        """Marshrut ko'rinishi"""
        if self.route_type == 'intercity':
            return f"{self.from_city.name_uz} → {self.to_city.name_uz}"
        else:
            return f"{self.from_district.name_uz} → {self.to_district.name_uz}"


class AnnouncementView(models.Model):
    """E'lon ko'rishlar statistikasi"""

    announcement = models.ForeignKey(Announcement, on_delete=models.CASCADE, related_name='views')
    user = models.ForeignKey(TelegramUser, on_delete=models.CASCADE)
    viewed_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Ko\'rish'
        verbose_name_plural = 'Ko\'rishlar'
        unique_together = ['announcement', 'user']