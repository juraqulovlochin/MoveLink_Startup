from django.contrib import admin
from .models import TelegramUser, DriverProfile


@admin.register(TelegramUser)
class TelegramUserAdmin(admin.ModelAdmin):
    list_display = ['telegram_id', 'full_name', 'phone_number', 'role', 'language', 'is_active', 'created_at']
    list_filter = ['role', 'language', 'is_active', 'created_at']
    search_fields = ['telegram_id', 'full_name', 'phone_number', 'username']
    readonly_fields = ['created_at', 'updated_at', 'last_activity']


@admin.register(DriverProfile)
class DriverProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'car_model', 'rating', 'total_trips', 'created_at']
    list_filter = ['created_at']
    search_fields = ['user__full_name', 'car_model', 'car_number']