from django.test import TestCase
from django.contrib.auth import get_user_model
from django.utils import timezone
from unittest.mock import patch
import datetime

from members.models import Member
from trainers.models import FitnessTrainer
from plans.models import FitnessPlan
from batches.models import BatchSchedule
from screenings.models import ScreeningSlot, HealthScreening
from members.models import Membership
from core.choices.screening import ScreeningStatus
from core.choices.membership import MembershipStatus
from core.choices.attendance import AttendanceStatus, CheckInMethod, ScanOutcome
from attendance.services import AttendanceService
from attendance.models import Attendance, AttendanceLog

User = get_user_model()

class AttendanceServiceTestCase(TestCase):
    def setUp(self):
        # Create trainer user and profile
        self.trainer_user = User.objects.create_user(
            username='trainer_bob', password='password123', email='bob@fitpulse.com', role='TRAINER'
        )
        self.trainer = FitnessTrainer.objects.create(
            user=self.trainer_user,
            trainer_name='Trainer Bob',
            qualification='Certified Fitness Expert',
            experience=8,
            specialization='General Fitness'
        )

        # Create member user and profile
        self.member_user = User.objects.create_user(
            username='member_surya', password='password123', email='surya@gmail.com', role='MEMBER'
        )
        self.member = Member.objects.create(
            user=self.member_user,
            phone='+1234567800',
            date_of_birth=datetime.date(1995, 5, 15),
            gender='Male',
            qr_token='FITPULSE-B5C2D4A1'
        )

        # Create screening slot and complete screening
        self.slot = ScreeningSlot.objects.create(
            trainer=self.trainer,
            date=datetime.date.today(),
            time=datetime.time(10, 0),
            capacity=1,
            is_booked=True
        )
        self.screening = HealthScreening.objects.create(
            member=self.member,
            slot=self.slot,
            status=ScreeningStatus.COMPLETED,
            height=175.0,
            weight=75.0,
            goal='General Fitness'
        )

        # Create Plan and Batch
        self.plan = FitnessPlan.objects.create(
            plan_name='General Fitness Plan',
            description='Fitness plan for tests',
            fee=2500,
            duration=60
        )
        # Class timing: 06:00 AM - 07:30 AM
        self.batch = BatchSchedule.objects.create(
            fitness_plan=self.plan,
            batch_name='Morning Batch',
            timing='06:00 AM - 07:30 AM',
            trainer=self.trainer,
            days='Mon-Sat',
            start_date=datetime.date.today(),
            max_members=20
        )

        # Create Active Membership
        self.membership = Membership.objects.create(
            member=self.member,
            fitness_plan=self.plan,
            batch=self.batch,
            trainer=self.trainer,
            fee=2500,
            duration_months=3,
            status=MembershipStatus.ACTIVE
        )

    def test_attendance_checkin_success_present_window(self):
        """
        Check-in 10 minutes before class start time (05:50 AM) should succeed and record Present.
        """
        mock_now = datetime.datetime(2026, 8, 2, 5, 50, 0)
        with patch('attendance.services.AttendanceService._get_now', return_value=mock_now):
            result = AttendanceService.mark_attendance(
                qr_token=self.member.qr_token,
                trainer_user=self.trainer_user,
                check_in_method='QR_SCAN'
            )
            self.assertEqual(result['status'], 'success')
            self.assertEqual(result['check_in_status'], 'Present')

            # Verify saved attendance model fields
            attendance = Attendance.objects.get(member=self.member)
            self.assertEqual(attendance.status, AttendanceStatus.PRESENT)
            self.assertEqual(attendance.check_in_method, CheckInMethod.QR)

    def test_attendance_checkin_success_within_present_window_late(self):
        """
        Check-in 10 minutes after class starts (06:10 AM) is within the grace Present window and should record Present.
        """
        mock_now = datetime.datetime(2026, 8, 2, 6, 10, 0)
        with patch('attendance.services.AttendanceService._get_now', return_value=mock_now):
            result = AttendanceService.mark_attendance(
                qr_token=self.member.qr_token,
                trainer_user=self.trainer_user,
                check_in_method='NAME_SEARCH'
            )
            self.assertEqual(result['status'], 'success')
            self.assertEqual(result['check_in_status'], 'Present')

            # Verify saved attendance model fields
            attendance = Attendance.objects.get(member=self.member)
            self.assertEqual(attendance.status, AttendanceStatus.PRESENT)
            self.assertEqual(attendance.check_in_method, CheckInMethod.NAME)

    def test_attendance_checkin_denied_too_early(self):
        """
        Check-in 30 minutes before class start time (05:30 AM) should fail.
        """
        mock_now = datetime.datetime(2026, 8, 2, 5, 30, 0)
        with patch('attendance.services.AttendanceService._get_now', return_value=mock_now):
            result = AttendanceService.mark_attendance(
                qr_token=self.member.qr_token,
                trainer_user=self.trainer_user,
                check_in_method='MEMBERSHIP_ID'
            )
            self.assertEqual(result['status'], 'error')
            self.assertIn("too early", result['message'])

            # Verify it is not saved to Attendance, but logs a failure
            self.assertFalse(Attendance.objects.filter(member=self.member).exists())
            log = AttendanceLog.objects.filter(member=self.member).last()
            self.assertEqual(log.scan_outcome, ScanOutcome.FAILURE)
            self.assertIn("too early", log.rejection_reason)

    def test_attendance_checkin_success_during_class_late(self):
        """
        Check-in 20 minutes after class starts (06:20 AM) should succeed and record Late.
        """
        mock_now = datetime.datetime(2026, 8, 2, 6, 20, 0)
        with patch('attendance.services.AttendanceService._get_now', return_value=mock_now):
            result = AttendanceService.mark_attendance(
                qr_token=self.member.qr_token,
                trainer_user=self.trainer_user,
                check_in_method='QR_SCAN'
            )
            self.assertEqual(result['status'], 'success')
            self.assertEqual(result['check_in_status'], 'Late')

            # Verify saved attendance model fields
            attendance = Attendance.objects.get(member=self.member)
            self.assertEqual(attendance.status, AttendanceStatus.LATE)

    def test_attendance_checkin_denied_after_class_ends(self):
        """
        Check-in 10 minutes after class ends (07:40 AM) should fail and show 'missed the session'.
        """
        mock_now = datetime.datetime(2026, 8, 2, 7, 40, 0)
        with patch('attendance.services.AttendanceService._get_now', return_value=mock_now):
            result = AttendanceService.mark_attendance(
                qr_token=self.member.qr_token,
                trainer_user=self.trainer_user,
                check_in_method='QR_SCAN'
            )
            self.assertEqual(result['status'], 'error')
            self.assertIn("missed the session", result['message'])

            # Verify it is not saved to Attendance, but logs a failure
            self.assertFalse(Attendance.objects.filter(member=self.member).exists())
            log = AttendanceLog.objects.filter(member=self.member).last()
            self.assertEqual(log.scan_outcome, ScanOutcome.FAILURE)
            self.assertIn("missed the session", log.rejection_reason)
