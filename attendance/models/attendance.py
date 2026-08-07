from django.db import models
from core.choices.attendance import AttendanceStatus, CheckInMethod
from ..managers import AttendanceManager

class Attendance(models.Model):
    member = models.ForeignKey(
        'members.Member', 
        on_delete=models.CASCADE, 
        related_name='attendances'
    )
    trainer = models.ForeignKey(
        'trainers.FitnessTrainer', 
        on_delete=models.CASCADE, 
        related_name='attendances'
    )
    batch = models.ForeignKey(
        'batches.BatchSchedule', 
        on_delete=models.CASCADE, 
        related_name='attendances'
    )
    attendance_date = models.DateField(auto_now_add=True)
    check_in_time = models.TimeField(auto_now_add=True)
    status = models.CharField(
        max_length=20, 
        choices=AttendanceStatus.choices, 
        default=AttendanceStatus.PRESENT
    )
    check_in_method = models.CharField(
        max_length=20,
        choices=CheckInMethod.choices,
        default=CheckInMethod.QR
    )

    objects = AttendanceManager()

    def __str__(self):
        return f"{self.member} - {self.attendance_date} ({self.get_status_display()})"
