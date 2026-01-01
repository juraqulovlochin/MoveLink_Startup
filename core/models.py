from django.db import models
from django.utils import timezone


class TelegramUser(models.Model):
    """Telegram foydalanuvchilari"""

    LANGUAGE_CHOICES = [
        ('uz', 'O\'zbekcha'),
        ('ru', 'Русский'),
        ('en', 'English'),
    ]

    ROLE_CHOICES = [
        ('driver', 'Haydovchi'),
        ('passenger', 'Yo\'lovchi'),
    ]

    telegram_id = models.BigIntegerField(unique=True, verbose_name='Telegram ID')
    username = models.CharField(max_length=255, null=True, blank=True, verbose_name='Username')
    full_name = models.CharField(max_length=255, verbose_name='Ism Familiya')
    phone_number = models.CharField(max_length=20, null=True, blank=True, verbose_name='Telefon raqam')

    language = models.CharField(max_length=2, choices=LANGUAGE_CHOICES, default='uz', verbose_name='Til')
    role = models.CharField(max_length=10, choices=ROLE_CHOICES, null=True, blank=True, verbose_name='Rol')

    is_active = models.BooleanField(default=True, verbose_name='Faol')
    is_blocked = models.BooleanField(default=False, verbose_name='Bloklangan')

    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Yaratilgan vaqt')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='Yangilangan vaqt')
    last_activity = models.DateTimeField(default=timezone.now, verbose_name='Oxirgi faollik')

    class Meta:
        verbose_name = 'Foydalanuvchi'
        verbose_name_plural = 'Foydalanuvchilar'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.full_name} ({self.telegram_id})"


class DriverProfile(models.Model):
    """Haydovchi profili"""

    user = models.OneToOneField(TelegramUser, on_delete=models.CASCADE, related_name='driver_profile')
    car_model = models.CharField(max_length=255, verbose_name='Mashina rusumi')
    car_number = models.CharField(max_length=20, null=True, blank=True, verbose_name='Mashina raqami')
    car_color = models.CharField(max_length=50, null=True, blank=True, verbose_name='Mashina rangi')

    rating = models.DecimalField(max_digits=3, decimal_places=2, default=5.0, verbose_name='Reyting')
    total_trips = models.IntegerField(default=0, verbose_name='Jami safarlar')

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Haydovchi profili'
        verbose_name_plural = 'Haydovchi profillari'

    def __str__(self):
        return f"{self.user.full_name} - {self.car_model}"