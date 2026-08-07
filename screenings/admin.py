from django.contrib import admin
from .models import ScreeningSlot, HealthScreening

@admin.register(ScreeningSlot)
class ScreeningSlotAdmin(admin.ModelAdmin):
    list_display = ['date', 'time', 'trainer', 'is_booked']
    list_filter = ['date', 'is_booked', 'trainer']
    search_fields = ['trainer__trainer_name']

@admin.register(HealthScreening)
class HealthScreeningAdmin(admin.ModelAdmin):
    list_display = ['member', 'slot', 'status']
    list_filter = ['status', 'slot__date']
    search_fields = ['member__user__username', 'notes']
