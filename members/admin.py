from django.contrib import admin
from .models import Member, Membership

@admin.register(Member)
class MemberAdmin(admin.ModelAdmin):
    list_display = ['user', 'phone', 'gender', 'join_date']
    search_fields = ['user__username', 'user__first_name', 'user__last_name', 'phone']

@admin.register(Membership)
class MembershipAdmin(admin.ModelAdmin):
    list_display = ['member', 'fitness_plan', 'batch', 'trainer', 'status', 'start_date']
    list_filter = ['status', 'start_date', 'fitness_plan', 'batch']
    search_fields = ['member__user__username', 'trainer__trainer_name']