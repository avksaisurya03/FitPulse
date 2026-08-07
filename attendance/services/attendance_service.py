import datetime
from django.utils import timezone
from django.contrib.auth import get_user_model
from members.models import Member, Membership
from trainers.models import FitnessTrainer
from batches.models import BatchSchedule
from attendance.models import Attendance, AttendanceLog
from core.choices.attendance import AttendanceStatus, ScanOutcome
from core.choices.membership import MembershipStatus

User = get_user_model()

class AttendanceService:
    @classmethod
    def mark_attendance(cls, qr_token, trainer_user, check_in_method='QR_SCAN'):
        """
        Coordinates the entire QR scan attendance check-in pipeline.
        Returns a dict indicating status, message, and details.
        """
        # 1. Validate Trainer
        trainer = cls.validate_trainer(trainer_user)
        if not trainer:
            cls.log_scan(qr_token=qr_token, trainer=None, outcome=ScanOutcome.FAILURE, reason="Scan Denied: User is not a Fitness Trainer.")
            return {'status': 'error', 'message': 'Scan Denied: User is not a Fitness Trainer.', 'code': 403}

        # 2. Fetch Member by Token
        member = cls.fetch_member_by_token(qr_token)
        if not member:
            cls.log_scan(qr_token=qr_token, trainer=trainer, outcome=ScanOutcome.FAILURE, reason="Access Denied: Invalid QR code.")
            return {'status': 'error', 'message': 'Access Denied: Invalid QR code.', 'code': 404}

        # 3. Validate Active Membership
        membership = cls.validate_membership(member)
        if isinstance(membership, str):  # returns error message string if invalid
            cls.log_scan(qr_token=qr_token, member=member, trainer=trainer, outcome=ScanOutcome.FAILURE, reason=membership)
            return {'status': 'error', 'message': membership, 'code': 403}

        # 4. Validate Trainer Assignment
        trainer_ok = cls.validate_trainer_assignment(membership, trainer)
        if not trainer_ok:
            reason = f"Access Denied: Not assigned to Trainer {trainer.trainer_name}."
            cls.log_scan(qr_token=qr_token, member=member, trainer=trainer, outcome=ScanOutcome.FAILURE, reason=reason)
            return {'status': 'error', 'message': reason, 'code': 403}

        # 5. Validate Batch Assignment
        batch = cls.validate_batch_assignment(membership)
        if not batch:
            reason = "Access Denied: No active batch assigned to membership."
            cls.log_scan(qr_token=qr_token, member=member, trainer=trainer, outcome=ScanOutcome.FAILURE, reason=reason)
            return {'status': 'error', 'message': reason, 'code': 403}

        # 5.5 Validate Batch Timing window
        timing_error = cls.validate_batch_timing(batch)
        if timing_error:
            cls.log_scan(qr_token=qr_token, member=member, trainer=trainer, outcome=ScanOutcome.FAILURE, reason=timing_error)
            return {'status': 'error', 'message': timing_error, 'code': 403}

        # 6. Check for Duplicate Attendance Today
        existing_att = cls.check_duplicate_attendance(member)
        if existing_att:
            msg = f"Attendance Already Marked for today as {existing_att.get_status_display()}."
            cls.log_scan(qr_token=qr_token, member=member, trainer=trainer, outcome=ScanOutcome.WARNING, reason=msg)
            return {
                'status': 'warning',
                'message': msg,
                'member_name': f"{member.user.first_name or member.user.username}",
                'workout': batch.fitness_plan.plan_name,
                'trainer': trainer.trainer_name
            }

        # 7. Determine Present/Late status
        status = cls.determine_attendance_status(batch)

        # 8. Record Attendance
        attendance = Attendance.objects.create(
            member=member,
            trainer=trainer,
            batch=batch,
            status=status,
            check_in_method=check_in_method
        )

        # 9. Create Success Audit Log
        cls.log_scan(qr_token=qr_token, member=member, trainer=trainer, outcome=ScanOutcome.SUCCESS)

        member_name = member.user.first_name or member.user.username
        now_time = timezone.localtime().time()
        greeting = f"Good Morning {member_name}!" if now_time.hour < 12 else f"Good Afternoon {member_name}!"

        return {
            'status': 'success',
            'message': f'{greeting} Attendance Marked successfully.',
            'check_in_status': attendance.get_status_display(),
            'member_name': member_name,
            'workout': batch.fitness_plan.plan_name,
            'trainer': trainer.trainer_name
        }

    @staticmethod
    def validate_trainer(trainer_user):
        return getattr(trainer_user, 'trainer', None)

    @staticmethod
    def fetch_member_by_token(qr_token):
        return Member.objects.filter(qr_token=qr_token).select_related('user').first()

    @staticmethod
    def validate_membership(member):
        membership = Membership.objects.filter(member=member).select_related('batch', 'trainer', 'fitness_plan').first()
        if not membership:
            return "Access Denied: No membership enrollment found."
        
        # Validate Health Screening is completed
        from screenings.models import HealthScreening
        from core.choices.screening import ScreeningStatus
        has_screening = HealthScreening.objects.filter(member=member, status=ScreeningStatus.COMPLETED).exists()
        if not has_screening:
            return "Access Denied: Health screening must be completed before recording attendance."
        
        # Check active status
        if membership.status == MembershipStatus.FROZEN:
            return "Access Denied: Membership is Frozen."
        elif membership.status == MembershipStatus.EXPIRED:
            return "Access Denied: Membership is Expired."
        elif membership.status == MembershipStatus.CANCELLED:
            return "Access Denied: Membership is Cancelled."
        elif membership.status != MembershipStatus.ACTIVE:
            return f"Access Denied: Status is {membership.get_status_display()}."
            
        # Check expiry date
        if membership.days_remaining <= 0:
            return "Access Denied: Membership has expired."
        
        return membership

    @staticmethod
    def validate_trainer_assignment(membership, trainer):
        return membership.trainer == trainer

    @staticmethod
    def validate_batch_assignment(membership):
        return membership.batch

    @staticmethod
    def check_duplicate_attendance(member):
        today = timezone.localdate()
        return Attendance.objects.filter(member=member, attendance_date=today).first()

    @classmethod
    def _get_now(cls):
        return datetime.datetime.now()

    @classmethod
    def determine_attendance_status(cls, batch):
        now_time = cls._get_now().time()
        try:
            # timing is e.g. "06:00 AM - 07:30 AM" or "06:00 AM – 07:30 AM"
            timing_str = batch.timing.replace('–', '-').split('-')[0].strip()
            batch_start_dt = datetime.datetime.strptime(timing_str, "%I:%M %p")
            batch_start_time = batch_start_dt.time()
            
            today_dummy = datetime.date.today()
            dt_start = datetime.datetime.combine(today_dummy, batch_start_time)
            dt_now = datetime.datetime.combine(today_dummy, now_time)
            diff_minutes = (dt_now - dt_start).total_seconds() / 60
            
            if diff_minutes > 15:
                return AttendanceStatus.LATE
        except Exception:
            pass
        return AttendanceStatus.PRESENT

    @classmethod
    def validate_batch_timing(cls, batch):
        """
        Validates check-in is within the allowed window:
        - Allowed start: 10 minutes before batch start time.
        - Allowed end: when the batch ends.
        Any check-in outside this window is rejected.
        """
        now_time = cls._get_now().time()
        try:
            # timing is e.g. "06:00 AM - 07:30 AM" or "06:00 AM – 07:30 AM"
            timing_parts = batch.timing.replace('–', '-').split('-')
            start_str = timing_parts[0].strip()
            end_str = timing_parts[1].strip()
            
            batch_start_dt = datetime.datetime.strptime(start_str, "%I:%M %p")
            batch_end_dt = datetime.datetime.strptime(end_str, "%I:%M %p")
            
            today_dummy = datetime.date.today()
            dt_start = datetime.datetime.combine(today_dummy, batch_start_dt.time())
            dt_end = datetime.datetime.combine(today_dummy, batch_end_dt.time())
            dt_now = datetime.datetime.combine(today_dummy, now_time)
            
            diff_start = (dt_now - dt_start).total_seconds() / 60
            
            if diff_start < -10:
                return "Access Denied: Checked-in too early for the scheduled batch."
            elif dt_now > dt_end:
                return "Access Denied: You missed the session."
        except Exception:
            pass
        return None

    @staticmethod
    def log_scan(qr_token, member=None, trainer=None, outcome=ScanOutcome.SUCCESS, reason=None):
        AttendanceLog.objects.create(
            member=member,
            trainer=trainer,
            qr_token=qr_token,
            scan_outcome=outcome,
            rejection_reason=reason
        )
