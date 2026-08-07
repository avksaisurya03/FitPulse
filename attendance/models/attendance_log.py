from django.db import models
from core.choices.attendance import ScanOutcome

class AttendanceLog(models.Model):
    member = models.ForeignKey(
        'members.Member', 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True, 
        related_name='attendance_logs'
    )
    trainer = models.ForeignKey(
        'trainers.FitnessTrainer', 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True, 
        related_name='attendance_logs'
    )
    qr_token = models.CharField(max_length=100, blank=True, null=True)
    scanned_at = models.DateTimeField(auto_now_add=True)
    scan_outcome = models.CharField(
        max_length=20, 
        choices=ScanOutcome.choices, 
        default=ScanOutcome.SUCCESS
    )
    rejection_reason = models.TextField(blank=True, null=True)

    def __str__(self):
        member_name = self.member.user.username if self.member else "Unknown Member"
        return f"Scan by {member_name} at {self.scanned_at} - Outcome: {self.get_scan_outcome_display()}"
