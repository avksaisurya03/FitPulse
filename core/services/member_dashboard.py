from django.db.models import Q
from django.utils import timezone
from members.models import Member, Membership
from trainers.models import TrainerRemark
from attendance.models import Attendance
from screenings.models import HealthScreening
from payments.models import Payment

class MemberDashboardService:
    @staticmethod
    def get_dashboard_metrics(member):
        active_membership = Membership.objects.filter(member=member, status='ACTIVE').select_related('fitness_plan', 'batch', 'trainer').first()
        payments = Payment.objects.filter(member=member).order_by('-payment_date')
        
        # Calculate Attendance Rate
        attendances = Attendance.objects.filter(member=member)
        total_att = attendances.count()
        present_late = attendances.present_or_late().count()
        attendance_rate = int((present_late / total_att) * 100) if total_att > 0 else 100
        
        # Health Screening status
        screening = HealthScreening.objects.filter(member=member).select_related('slot').order_by('-id').first()
        
        # Remarks
        remarks = TrainerRemark.objects.filter(member=member).select_related('trainer').order_by('-created_at')
        
        # Notifications / Alerts
        notifications = []
        if active_membership:
            days = active_membership.days_remaining
            if days <= 5:
                notifications.append(f"⚠ Membership expires in {days} days. Renew now.")
                
        if screening:
            from core.choices.screening import ScreeningStatus
            if screening.status == ScreeningStatus.PENDING:
                notifications.append(f"📅 Health Screening booked for {screening.slot.date} at {screening.slot.time.strftime('%I:%M %p')}.")
            elif screening.status == ScreeningStatus.APPROVED:
                notifications.append(f"✅ Health Screening approved by trainer/admin.")
                
        if remarks.exists():
            notifications.append(f"🔔 Trainer added a new remark: \"{remarks.first().remark}\"")

        return {
            'member': member,
            'active_membership': active_membership,
            'payments': payments,
            'attendance_rate': attendance_rate,
            'present_count': attendances.present().count(),
            'late_count': attendances.late().count(),
            'absent_count': attendances.absent().count(),
            'screening': screening,
            'remarks': remarks,
            'notifications': notifications,
        }
