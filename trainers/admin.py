from django.contrib import admin
from .models import FitnessTrainer, TrainerRemark

@admin.register(FitnessTrainer)
class FitnessTrainerAdmin(admin.ModelAdmin):
    list_display = ['trainer_name', 'trainer_type', 'specialization', 'experience']
    list_filter = ['trainer_type', 'experience']
    search_fields = ['trainer_name', 'specialization']

@admin.register(TrainerRemark)
class TrainerRemarkAdmin(admin.ModelAdmin):
    list_display = ['trainer', 'member', 'created_at']
    list_filter = ['created_at']
    search_fields = ['remark', 'member__user__username', 'trainer__trainer_name']