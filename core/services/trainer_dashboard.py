import datetime
from django.utils import timezone
from members.models import Membership
from attendance.models import Attendance
from screenings.models import HealthScreening
from batches.models import BatchSchedule
from core.choices.membership import MembershipStatus

class TrainerDashboardService:
    @staticmethod
    def get_dashboard_metrics(trainer):
        today = timezone.localdate()
        current_time = timezone.localtime().time()
        from core.choices.screening import ScreeningStatus

        # Query statistics
        assigned_memberships = Membership.objects.filter(trainer=trainer,status=MembershipStatus.ACTIVE).select_related('member__user', 'batch', 'fitness_plan')
        assigned_members_count = assigned_memberships.count()
        
        todays_attendance = Attendance.objects.filter(trainer=trainer, attendance_date=today).select_related('member__user')
        todays_attendance_count = todays_attendance.present_or_late().count()
        
        # Screenings lists
        all_trainer_screenings = HealthScreening.objects.filter(slot__trainer=trainer).select_related('member__user', 'slot')
        
        todays_screenings = all_trainer_screenings.filter(slot__date=today)
        pending_screenings = all_trainer_screenings.filter(status=ScreeningStatus.PENDING)
        in_progress_screenings = all_trainer_screenings.filter(status=ScreeningStatus.IN_PROGRESS)
        completed_screenings = all_trainer_screenings.filter(status=ScreeningStatus.COMPLETED)
        rejected_screenings = all_trainer_screenings.filter(status=ScreeningStatus.REJECTED)
        rescheduled_screenings = all_trainer_screenings.filter(status=ScreeningStatus.RESCHEDULED)
        
        # Today's screenings stats
        todays_screenings_total = todays_screenings.count()
        todays_screenings_completed = todays_screenings.filter(status=ScreeningStatus.COMPLETED).count()
        todays_screenings_pending = todays_screenings.filter(status=ScreeningStatus.PENDING).count()
        todays_screenings_inprogress = todays_screenings.filter(status=ScreeningStatus.IN_PROGRESS).count()
        todays_screenings_rescheduled = todays_screenings.filter(status=ScreeningStatus.RESCHEDULED).count()

        upcoming_screenings = all_trainer_screenings.filter(
            slot__date__gt=today,
            status__in=[ScreeningStatus.PENDING, ScreeningStatus.APPROVED, ScreeningStatus.RESCHEDULED]
        )
        
        pending_screenings_count = pending_screenings.count()
        
        # Active batches (Classes today)
        batches = BatchSchedule.objects.filter(trainer=trainer).select_related('fitness_plan')

        # Get Today's schedule timing
        todays_batches = []
        for b in batches:
            # timing is e.g. "06:00 AM - 07:30 AM"
            timing_str = b.timing.split('-')[0].strip()
            status = "Upcoming"
            try:
                batch_time = datetime.datetime.strptime(timing_str, "%I:%M %p").time()
                if batch_time.hour == current_time.hour:
                    status = "Today's Batch"
                elif batch_time.hour < current_time.hour:
                    status = "Completed Batch"
            except Exception:
                pass
            todays_batches.append({
                'batch': b,
                'status': status
            })

        # Sorting batches so active/upcoming comes first
        todays_batches.sort(key=lambda x: x['status'])

        return {
            'trainer': trainer,
            'assigned_memberships': assigned_memberships,
            'assigned_members_count': assigned_members_count,
            'todays_attendance': todays_attendance,
            'todays_attendance_count': todays_attendance_count,
            'pending_screenings_count': pending_screenings_count,
            'todays_batches': todays_batches,
            'todays_screenings': todays_screenings,
            'pending_screenings': pending_screenings,
            'in_progress_screenings': in_progress_screenings,
            'completed_screenings': completed_screenings,
            'rejected_screenings': rejected_screenings,
            'rescheduled_screenings': rescheduled_screenings,
            'upcoming_screenings': upcoming_screenings,
            'todays_screenings_total': todays_screenings_total,
            'todays_screenings_completed': todays_screenings_completed,
            'todays_screenings_pending': todays_screenings_pending,
            'todays_screenings_inprogress': todays_screenings_inprogress,
            'todays_screenings_rescheduled': todays_screenings_rescheduled,
        }
