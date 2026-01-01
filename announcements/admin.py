from django.contrib import admin
from django.utils.html import format_html
from .models import Region, District, City, Announcement, AnnouncementView


@admin.register(Region)
class RegionAdmin(admin.ModelAdmin):
    list_display = ['id', 'name_uz', 'name_ru', 'name_en', 'code', 'district_count']
    search_fields = ['name_uz', 'name_ru', 'name_en', 'code']
    list_per_page = 50
    ordering = ['name_uz']

    def district_count(self, obj):
        """Tumanlar soni"""
        count = obj.districts.count()
        return format_html('<b>{}</b> ta tuman', count)

    district_count.short_description = 'Tumanlar soni'


@admin.register(District)
class DistrictAdmin(admin.ModelAdmin):
    list_display = ['id', 'name_uz', 'name_ru', 'region', 'code']
    list_filter = ['region']
    search_fields = ['name_uz', 'name_ru', 'name_en', 'code', 'region__name_uz']
    list_per_page = 50
    ordering = ['region__name_uz', 'name_uz']
    autocomplete_fields = []  # Region uchun autocomplete

    def get_queryset(self, request):
        qs = super().get_queryset(request)
        return qs.select_related('region')


@admin.register(City)
class CityAdmin(admin.ModelAdmin):
    list_display = ['id', 'name_uz', 'name_ru', 'name_en', 'code', 'is_active', 'status_badge']
    list_filter = ['is_active']
    search_fields = ['name_uz', 'name_ru', 'name_en', 'code']
    list_editable = ['is_active']
    list_per_page = 50
    ordering = ['name_uz']

    def status_badge(self, obj):
        """Status belgisi"""
        if obj.is_active:
            return format_html('<span style="color: green;">✅ Faol</span>')
        return format_html('<span style="color: red;">❌ Nofaol</span>')

    status_badge.short_description = 'Holat'


@admin.register(Announcement)
class AnnouncementAdmin(admin.ModelAdmin):
    list_display = [
        'id',
        'user_info',
        'route_display',
        'departure_date',
        'departure_time',
        'seats_available',
        'price_per_person',
        'status_badge',
        'views_count',
        'created_at'
    ]
    list_filter = [
        'route_type',
        'status',
        'departure_date',
        'created_at',
        'user__role'
    ]
    search_fields = [
        'user__full_name',
        'user__telegram_id',
        'description',
        'from_city__name_uz',
        'to_city__name_uz',
        'from_district__name_uz',
        'to_district__name_uz'
    ]
    readonly_fields = [
        'created_at',
        'updated_at',
        'channel_message_id',
        'views_count'
    ]
    list_per_page = 50
    date_hierarchy = 'departure_date'
    ordering = ['-created_at']

    fieldsets = (
        ('Asosiy ma\'lumotlar', {
            'fields': ('user', 'route_type', 'status')
        }),
        ('Marshrut (Shaharlararo)', {
            'fields': ('from_city', 'to_city'),
            'classes': ('collapse',),
        }),
        ('Marshrut (Tumanlararo)', {
            'fields': ('from_region', 'from_district', 'to_region', 'to_district'),
            'classes': ('collapse',),
        }),
        ('Sana va vaqt', {
            'fields': ('departure_date', 'departure_time')
        }),
        ('E\'lon tafsilotlari', {
            'fields': ('seats_available', 'price_per_person', 'description')
        }),
        ('Qo\'shimcha', {
            'fields': ('channel_message_id', 'created_at', 'updated_at'),
            'classes': ('collapse',),
        }),
    )

    def get_queryset(self, request):
        qs = super().get_queryset(request)
        return qs.select_related(
            'user',
            'from_city', 'to_city',
            'from_region', 'from_district',
            'to_region', 'to_district'
        ).prefetch_related('views')

    def user_info(self, obj):
        """Foydalanuvchi ma'lumotlari"""
        role_badge = '🚗' if obj.user.role == 'driver' else '👤'
        return format_html(
            '{} <b>{}</b><br><small>{}</small>',
            role_badge,
            obj.user.full_name,
            obj.user.phone_number or 'Tel yo\'q'
        )

    user_info.short_description = 'Foydalanuvchi'

    def route_display(self, obj):
        """Marshrut ko'rinishi"""
        route = obj.get_route_display()
        type_badge = '🏙️' if obj.route_type == 'intercity' else '🏘️'
        return format_html('{} <b>{}</b>', type_badge, route)

    route_display.short_description = 'Marshrut'

    def status_badge(self, obj):
        """Status belgisi"""
        colors = {
            'active': 'green',
            'completed': 'blue',
            'cancelled': 'red'
        }
        icons = {
            'active': '✅',
            'completed': '✔️',
            'cancelled': '❌'
        }
        return format_html(
            '<span style="color: {};">{} {}</span>',
            colors.get(obj.status, 'gray'),
            icons.get(obj.status, '?'),
            obj.get_status_display()
        )

    status_badge.short_description = 'Holat'

    def views_count(self, obj):
        """Ko'rishlar soni"""
        count = obj.views.count()
        if count > 0:
            return format_html('<b style="color: green;">{} 👁️</b>', count)
        return format_html('<span style="color: gray;">0</span>')

    views_count.short_description = 'Ko\'rishlar'


@admin.register(AnnouncementView)
class AnnouncementViewAdmin(admin.ModelAdmin):
    list_display = [
        'id',
        'announcement_info',
        'viewer_info',
        'viewed_at'
    ]
    list_filter = ['viewed_at']
    search_fields = [
        'announcement__user__full_name',
        'user__full_name',
        'user__telegram_id'
    ]
    readonly_fields = ['announcement', 'user', 'viewed_at']
    list_per_page = 50
    date_hierarchy = 'viewed_at'
    ordering = ['-viewed_at']

    def get_queryset(self, request):
        qs = super().get_queryset(request)
        return qs.select_related(
            'announcement__user',
            'user',
            'announcement__from_city',
            'announcement__to_city'
        )

    def announcement_info(self, obj):
        """E'lon ma'lumotlari"""
        return format_html(
            '<b>{}</b><br><small>{}</small>',
            obj.announcement.get_route_display(),
            obj.announcement.departure_date.strftime('%d.%m.%Y')
        )

    announcement_info.short_description = 'E\'lon'

    def viewer_info(self, obj):
        """Ko'rgan foydalanuvchi"""
        role_badge = '🚗' if obj.user.role == 'driver' else '👤'
        return format_html(
            '{} <b>{}</b>',
            role_badge,
            obj.user.full_name
        )

    viewer_info.short_description = 'Ko\'rgan'

    def has_add_permission(self, request):
        """Qo'shishni o'chirish"""
        return False

    def has_change_permission(self, request, obj=None):
        """O'zgartirishni o'chirish"""
        return False