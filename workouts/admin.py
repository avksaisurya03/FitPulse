from django.contrib import admin
from .models import WorkoutCategory, Exercise

class ExerciseInline(admin.TabularInline):
    model = Exercise
    extra = 3

@admin.register(WorkoutCategory)
class WorkoutCategoryAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'duration')
    inlines = [ExerciseInline]

@admin.register(Exercise)
class ExerciseAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'category')
    list_filter = ('category',)
    search_fields = ('name',)
