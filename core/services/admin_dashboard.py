from django.utils import timezone
from django.db.models import Sum, Count, Q
from members.models import Member, Membership
from trainers.models import FitnessTrainer
from plans.models import FitnessPlan
from payments.models import Payment
from screenings.models import HealthScreening
from attendance.models import Attendance

class AdminDashboardService:
    @staticmethod
    def get_dashboard_metrics():
        today = timezone.localdate()
        
        total_members = Member.objects.count()
        total_trainers = FitnessTrainer.objects.count()
        total_plans = FitnessPlan.objects.count()
        
        total_revenue = Payment.objects.paid().total_revenue()
        todays_joining = Member.objects.filter(join_date=today).count()
        pending_screenings_count = HealthScreening.objects.pending().count()
        active_members_count = Membership.objects.active().count()
        
        # Expiring memberships in <= 7 days
        expiring_count = 0
        for mship in Membership.objects.active():
            if mship.days_remaining <= 7:
                expiring_count += 1
                
        # Overall attendance rate across gym
        all_atts = Attendance.objects.all()
        total_atts = all_atts.count()
        present_late_atts = all_atts.present_or_late().count()
        overall_attendance_rate = int((present_late_atts / total_atts) * 100) if total_atts > 0 else 100
        
        # Screenings list
        screenings = HealthScreening.objects.select_related('member__user', 'slot__trainer').pending().order_by('slot__date')

        return {
            'total_members': total_members,
            'total_trainers': total_trainers,
            'total_plans': total_plans,
            'total_revenue': total_revenue,
            'todays_joining': todays_joining,
            'pending_screenings_count': pending_screenings_count,
            'active_members_count': active_members_count,
            'expiring_count': expiring_count,
            'overall_attendance_rate': overall_attendance_rate,
            'screenings': screenings,
        }
