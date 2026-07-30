from django.contrib import admin
from .models import Member, Membership, Payment, ScreeningSlot, HealthScreening, TrainerRemark, Attendance

# Register your models here.
admin.site.register(Member)
admin.site.register(Membership)
admin.site.register(Payment)
admin.site.register(ScreeningSlot)
admin.site.register(HealthScreening)
admin.site.register(TrainerRemark)
admin.site.register(Attendance)