from django.test import TestCase
from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.core.exceptions import ValidationError
from members.models import Member
from trainers.models import FitnessTrainer
from screenings.models import ScreeningSlot, HealthScreening
from screenings.services import ScreeningService
from screenings.forms import HealthScreeningForm
from core.choices.screening import ScreeningStatus
from core.choices.member import FitnessGoal
from core.choices.membership import MembershipStatus
from members.services import MembershipService
from plans.models import FitnessPlan
from batches.models import BatchSchedule
import datetime

User = get_user_model()

class HealthScreeningTestCase(TestCase):
    def setUp(self):
        # Create trainer user
        self.trainer_user = User.objects.create_user(
            username='trainer_joe', password='password123', email='joe@fitpulse.com', role='TRAINER'
        )
        self.trainer = FitnessTrainer.objects.create(
            user=self.trainer_user,
            trainer_name='Trainer Joe',
            qualification='B.Sc. Sports Science',
            experience=5,
            specialization='Strength & Conditioning'
        )
        
        # Create member user
        self.member_user = User.objects.create_user(
            username='member_alice', password='password123', email='alice@gmail.com', role='MEMBER'
        )
        self.member = Member.objects.create(
            user=self.member_user,
            phone='+1234567890',
            date_of_birth=datetime.date(2000, 1, 1),
            gender='Female'
        )

        # Create screening slot
        self.slot = ScreeningSlot.objects.create(
            trainer=self.trainer,
            date=datetime.date.today() + datetime.timedelta(days=1),
            time=datetime.time(10, 0),
            capacity=1
        )
        
        # Create dummy PDF for certificate upload
        self.dummy_pdf = SimpleUploadedFile(
            "medical_cert.pdf",
            b"dummy pdf content here...",
            content_type="application/pdf"
        )

    def test_screening_form_valid(self):
        form_data = {
            'height': 175.5,
            'weight': 70.0,
            'goal': FitnessGoal.MUSCLE_GAIN,
            'has_diabetes': False,
            'diabetes_details': '',
            'has_asthma': True,
            'asthma_details': 'Use inhaler occasionally',
            'has_heart_disease': False,
            'heart_disease_details': '',
            'has_previous_surgery': False,
            'surgery_details': '',
            'has_allergies': False,
            'allergy_details': '',
        }
        file_data = {
            'certificate': self.dummy_pdf
        }
        form = HealthScreeningForm(data=form_data, files=file_data)
        self.assertTrue(form.is_valid(), form.errors)

    def test_screening_form_invalid_height_weight(self):
        form_data = {
            'height': -5.0, # invalid
            'weight': 0.0,  # invalid
            'goal': FitnessGoal.MUSCLE_GAIN,
        }
        file_data = {
            'certificate': self.dummy_pdf
        }
        form = HealthScreeningForm(data=form_data, files=file_data)
        self.assertFalse(form.is_valid())
        self.assertIn('height', form.errors)
        self.assertIn('weight', form.errors)

    def test_screening_form_too_large_certificate(self):
        # Create a file larger than 5MB (e.g. 6MB)
        large_file = SimpleUploadedFile(
            "large_cert.pdf",
            b"a" * (6 * 1024 * 1024),
            content_type="application/pdf"
        )
        form_data = {
            'height': 170.0,
            'weight': 65.0,
            'goal': FitnessGoal.GENERAL,
        }
        file_data = {
            'certificate': large_file
        }
        form = HealthScreeningForm(data=form_data, files=file_data)
        self.assertFalse(form.is_valid())
        self.assertIn('certificate', form.errors)

    def test_book_screening_service_success(self):
        form_data = {
            'height': 170.0,
            'weight': 65.0,
            'goal': FitnessGoal.WEIGHT_LOSS,
            'has_diabetes': False,
            'diabetes_details': '',
            'has_asthma': False,
            'asthma_details': '',
            'has_heart_disease': False,
            'heart_disease_details': '',
            'has_previous_surgery': False,
            'surgery_details': '',
            'has_allergies': False,
            'allergy_details': '',
            'certificate': self.dummy_pdf
        }
        
        result = ScreeningService.book_screening(self.member, self.slot.id, form_data)
        self.assertEqual(result['status'], 'success')
        
        screening = result['screening']
        self.assertEqual(screening.height, 170.0)
        self.assertEqual(screening.weight, 65.0)
        self.assertEqual(screening.goal, FitnessGoal.WEIGHT_LOSS)
        self.assertEqual(screening.status, ScreeningStatus.PENDING)
        
        # Verify slot is marked booked
        self.slot.refresh_from_db()
        self.assertTrue(self.slot.is_booked)

    def test_complete_screening_updates_member_profile(self):
        # Create a booked screening
        screening = HealthScreening.objects.create(
            member=self.member,
            slot=self.slot,
            status=ScreeningStatus.IN_PROGRESS,
            height=180.0,
            weight=80.0,
            goal=FitnessGoal.STRENGTH,
            certificate=self.dummy_pdf
        )
        
        # Verify member profile metrics are initially empty
        self.assertNil = lambda x: self.assertIsNone(x)
        self.assertIsNone(self.member.height)
        self.assertIsNone(self.member.weight)
        self.assertIsNone(self.member.bmi)
        self.assertIsNone(self.member.fitness_goal)
        
        # Complete screening
        ScreeningService.complete_screening(screening.id, "Excellent health and physical fitness.")
        
        from decimal import Decimal
        # Verify member profile was synchronized
        self.member.refresh_from_db()
        self.assertEqual(self.member.height, 180.0)
        self.assertEqual(self.member.weight, 80.0)
        self.assertEqual(self.member.fitness_goal, FitnessGoal.STRENGTH)
        
        # Calculated BMI check: 80 / (1.8^2) = 80 / 3.24 = 24.69 -> 24.7
        self.assertEqual(self.member.bmi, Decimal('24.7'))

    def test_enrollment_guard_requires_completed_status(self):
        # Create plan and batch
        plan = FitnessPlan.objects.create(
            plan_name='Pro Plan',
            plan_type='Regular',
            description='Intense weight training',
            duration=40,
            fee=3000
        )
        batch = BatchSchedule.objects.create(
            batch_name='Morning Warriors',
            timing='06:00 AM - 07:30 AM',
            days='Mon, Wed, Fri',
            start_date=datetime.date.today(),
            fitness_plan=plan,
            trainer=self.trainer,
            max_members=20
        )

        # 1. No screening booked -> Enrollment Denied
        result = MembershipService.enroll_in_plan(self.member, batch, 'UPI')
        self.assertEqual(result['status'], 'error')
        self.assertIn("must complete your health screening", result['message'])

        # 2. Screening PENDING -> Enrollment Denied
        screening = HealthScreening.objects.create(
            member=self.member,
            slot=self.slot,
            status=ScreeningStatus.PENDING,
            height=170.0,
            weight=60.0,
            goal=FitnessGoal.GENERAL,
            certificate=self.dummy_pdf
        )
        result = MembershipService.enroll_in_plan(self.member, batch, 'UPI')
        self.assertEqual(result['status'], 'error')

        # 3. Screening APPROVED -> Enrollment still Denied (restricted to COMPLETED only)
        screening.status = ScreeningStatus.APPROVED
        screening.save()
        result = MembershipService.enroll_in_plan(self.member, batch, 'UPI')
        self.assertEqual(result['status'], 'error')

        # 4. Screening COMPLETED -> Enrollment Succeeds
        screening.status = ScreeningStatus.COMPLETED
        screening.save()
        result = MembershipService.enroll_in_plan(self.member, batch, 'UPI')
        self.assertEqual(result['status'], 'success')

    def test_cannot_enroll_if_already_active_membership(self):
        # Create completed screening
        HealthScreening.objects.create(
            member=self.member,
            slot=self.slot,
            status=ScreeningStatus.COMPLETED,
            height=170.0,
            weight=60.0,
            goal=FitnessGoal.GENERAL,
            certificate=self.dummy_pdf
        )

        plan1 = FitnessPlan.objects.create(plan_name='Plan A', plan_type='Regular', description='A', duration=40, fee=1000)
        plan2 = FitnessPlan.objects.create(plan_name='Plan B', plan_type='Regular', description='B', duration=40, fee=1000)

        batch1 = BatchSchedule.objects.create(batch_name='Batch A', timing='06:00 AM - 07:30 AM', days='Mon', start_date=datetime.date.today(), fitness_plan=plan1, trainer=self.trainer, max_members=20)
        batch2 = BatchSchedule.objects.create(batch_name='Batch B', timing='08:00 AM - 09:30 AM', days='Tue', start_date=datetime.date.today(), fitness_plan=plan2, trainer=self.trainer, max_members=20)

        # First enrollment succeeds
        result1 = MembershipService.enroll_in_plan(self.member, batch1, 'UPI')
        self.assertEqual(result1['status'], 'success')

        # Second enrollment fails (already has active membership)
        result2 = MembershipService.enroll_in_plan(self.member, batch2, 'UPI')
        self.assertEqual(result2['status'], 'error')
        self.assertIn("already enrolled in an active fitness plan", result2['message'])
