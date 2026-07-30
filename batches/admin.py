from django.contrib import admin
from .models import BatchSchedule

@admin.register(BatchSchedule)
class BatchScheduleAdmin(admin.ModelAdmin):
    list_display = ('id', 'batch_name', 'fitness_plan', 'start_date', 'timing', 'days', 'max_members')
    list_filter = ('fitness_plan',)
    search_fields = ('batch_name', 'fitness_plan__plan_name')