from django.contrib import admin
from .models import Attendance, AttendanceLog

@admin.register(Attendance)
class AttendanceAdmin(admin.ModelAdmin):
    list_display = ['member', 'trainer', 'batch', 'attendance_date', 'check_in_time', 'status']
    list_filter = ['status', 'attendance_date', 'batch']
    search_fields = ['member__user__username', 'trainer__trainer_name']

@admin.register(AttendanceLog)
class AttendanceLogAdmin(admin.ModelAdmin):
    list_display = ['qr_token', 'member', 'trainer', 'scanned_at', 'scan_outcome']
    list_filter = ['scan_outcome', 'scanned_at']
    search_fields = ['qr_token', 'member__user__username', 'rejection_reason']
