from django.contrib import admin
from .models import FitnessPlan
# Register your models here.

@admin.register(FitnessPlan)
class FitnessPlanAdmin(admin.ModelAdmin):
    list_display = ('id', 'plan_name', 'plan_type', 'fee', 'duration')
    list_filter = ('plan_type',)
    search_fields = ('plan_name',)
    readonly_fields = ('duration',)
