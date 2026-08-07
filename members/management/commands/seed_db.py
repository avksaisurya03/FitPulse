import datetime
import secrets
from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from core.choices.user_roles import UserRole
from core.choices.screening import ScreeningStatus
from core.choices.membership import MembershipStatus
from core.choices.payment import PaymentStatus
from workouts.models import WorkoutCategory, Exercise
from trainers.models import FitnessTrainer
from plans.models import FitnessPlan
from batches.models import BatchSchedule
from members.models import Member, Membership
from screenings.models import ScreeningSlot, HealthScreening
from payments.models import Payment

User = get_user_model()

class Command(BaseCommand):
    help = 'Seeds the database with mock gym data (trainers, plans, members, and schedules) using dynamic dates.'

    def handle(self, *args, **options):
        self.stdout.write("Starting database seeding...")

        # 1. Create Admin/Superuser if not exists
        if not User.objects.filter(username="admin").exists():
            admin_user = User.objects.create_superuser("admin", "admin@fitpulse.com", "admin1234")
            admin_user.role = UserRole.ADMIN
            admin_user.save()
            self.stdout.write(self.style.SUCCESS("Superuser 'admin' created with password: 'admin1234'"))

        # Helper to create login accounts
        def get_or_create_user(username, email, password, first_name, role=UserRole.MEMBER):
            user, created = User.objects.get_or_create(
                username=username,
                defaults={
                    'email': email,
                    'first_name': first_name,
                    'is_staff': False,
                    'role': role
                }
            )
            if created:
                user.set_password(password)
                user.save()
            return user

        # 2. Create Trainer Users & Profiles
        t_john_user = get_or_create_user("john_trainer", "john@fitpulse.com", "trainer1234", "John", role=UserRole.TRAINER)
        t_sarah_user = get_or_create_user("sarah_trainer", "sarah@fitpulse.com", "trainer1234", "Sarah", role=UserRole.TRAINER)
        t_mike_user = get_or_create_user("mike_trainer", "mike@fitpulse.com", "trainer1234", "Mike", role=UserRole.TRAINER)

        trainer_john, _ = FitnessTrainer.objects.get_or_create(
            user=t_john_user,
            defaults={
                'trainer_name': "John Coach",
                'qualification': "Certified Personal Trainer (CPT-NASM)",
                'experience': 5,
                'specialization': "Weight Loss & Strength Training",
                'trainer_type': "Personal"
            }
        )
        trainer_sarah, _ = FitnessTrainer.objects.get_or_create(
            user=t_sarah_user,
            defaults={
                'trainer_name': "Sarah Coach",
                'qualification': "Yoga Alliance Certified (RYT-500)",
                'experience': 7,
                'specialization': "Vinyasa Flow & Pranayama",
                'trainer_type': "Regular"
            }
        )
        trainer_mike, _ = FitnessTrainer.objects.get_or_create(
            user=t_mike_user,
            defaults={
                'trainer_name': "Mike Coach",
                'qualification': "Strength & Conditioning Specialist (CSCS)",
                'experience': 6,
                'specialization': "Functional & Athletic Performance",
                'trainer_type': "Regular"
            }
        )
        self.stdout.write(self.style.SUCCESS("Trainers created successfully."))

        # 3. Create Workout Categories and Exercises
        workout_configs = {
            'Cardio': (30, 'High-intensity cardiovascular drills for metabolism boosting.', [
                ('Treadmill Interval', 'Incline treadmill sprint intervals.'),
                ('Cycling Endurance', 'Steady-state aerobic base building cycling.'),
                ('Benefits', 'Enhances lung capacity, heart strength, and calorie burn.')
            ]),
            'HIIT': (25, 'High intensity intervals triggering rapid afterburn.', [
                ('Burpee Climbers', 'Full body cardiovascular core exercises.'),
                ('Benefits', 'Saves training time and optimizes metabolic rates.')
            ]),
            'Strength Training': (45, 'Hypertrophy and functional resistance lifting.', [
                ('Barbell Squats', 'Targeting lower body posterior chain power.'),
                ('Deadlifts', 'Posterior chain strength stabilization.'),
                ('Benefits', 'Increases bone density and muscle mass.')
            ]),
            'Yoga': (20, 'Mindfulness, flexibility, and breathing exercises.', [
                ('Asanas Vinyasa', 'Dynamic flow transition postures.'),
                ('Pranayama Core', 'Breathing exercises for parasympathetic nervous systems.'),
                ('Benefits', 'Reduces muscle soreness and manages stress levels.')
            ])
        }

        categories = {}
        for name, config in workout_configs.items():
            dur, desc, exercises = config
            cat, _ = WorkoutCategory.objects.get_or_create(
                name=name,
                defaults={'duration': dur, 'description': desc}
            )
            categories[name] = cat
            for ex_name, ex_desc in exercises:
                Exercise.objects.get_or_create(category=cat, name=ex_name, defaults={'description': ex_desc})
                
        self.stdout.write(self.style.SUCCESS("Workout categories and exercises created."))

        # 4. Create Fitness Plans
        plan_weight_loss, _ = FitnessPlan.objects.get_or_create(
            plan_name="Weight Loss Plan",
            defaults={
                'plan_type': "Regular",
                'description': "Burn body fat and increase metabolic capacity.",
                'fee': 2000,
                'duration': 55  # Cardio (30) + HIIT (25)
            }
        )
        plan_weight_loss.workout_categories.add(categories['Cardio'], categories['HIIT'])
        plan_weight_loss.trainers.add(trainer_john, trainer_sarah)

        plan_muscle_gain, _ = FitnessPlan.objects.get_or_create(
            plan_name="Muscle Gain Plan",
            defaults={
                'plan_type': "Premium",
                'description': "Hypertrophy strength plan with a personal trainer.",
                'fee': 3500,
                'duration': 45  # Strength (45)
            }
        )
        plan_muscle_gain.workout_categories.add(categories['Strength Training'])
        plan_muscle_gain.trainers.add(trainer_john, trainer_mike)
        self.stdout.write(self.style.SUCCESS("Fitness plans created."))

        # 5. Create Batches
        batch_morning, _ = BatchSchedule.objects.get_or_create(
            batch_name="Morning Weight Loss",
            defaults={
                'fitness_plan': plan_weight_loss,
                'trainer': trainer_john,
                'timing': "06:00 AM - 07:30 AM",
                'days': "Mon, Tue, Wed, Thu, Fri, Sat",
                'max_members': 30,
                'start_date': datetime.date.today(),
                'end_date': datetime.date.today() + datetime.timedelta(days=90)
            }
        )

        batch_evening, _ = BatchSchedule.objects.get_or_create(
            batch_name="Evening Muscle Gain",
            defaults={
                'fitness_plan': plan_muscle_gain,
                'trainer': trainer_mike,
                'timing': "06:00 PM - 07:30 PM",
                'days': "Mon, Wed, Fri, Sat",
                'max_members': 20,
                'start_date': datetime.date.today(),
                'end_date': datetime.date.today() + datetime.timedelta(days=90)
            }
        )
        self.stdout.write(self.style.SUCCESS("Batches created."))

        # 6. Create Test Member User & Profile
        member_user = get_or_create_user("member_test", "member@fitpulse.com", "member1234", "Rahul", role=UserRole.MEMBER)
        member, _ = Member.objects.get_or_create(
            user=member_user,
            defaults={
                'phone': "9876543210",
                'gender': "Male",
                'weight': 82.50,
                'height': 180.00
            }
        )
        self.stdout.write(self.style.SUCCESS("Member 'member_test' created with password: 'member1234'"))

        # 7. Create slots
        trainers = [trainer_john, trainer_sarah, trainer_mike]
        today = datetime.date.today()
        slots_timings = [
            datetime.time(9, 0),
            datetime.time(9, 30),
            datetime.time(10, 0),
            datetime.time(10, 30),
            datetime.time(11, 0),
            datetime.time(11, 30),
            datetime.time(14, 0),
            datetime.time(14, 30),
            datetime.time(15, 0),
            datetime.time(15, 30),
            datetime.time(16, 0),
        ]
        
        for offset in range(1, 8):
            date = today + datetime.timedelta(days=offset)
            for t_time in slots_timings:
                ScreeningSlot.objects.get_or_create(
                    date=date,
                    time=t_time,
                    trainer=trainers[0],
                    defaults={'is_booked': False}
                )

        # 8. Create completed health screening for member
        slot, _ = ScreeningSlot.objects.get_or_create(
            date=datetime.date.today(),
            time=datetime.time(9, 0),
            defaults={
                'trainer': trainer_john,
                'is_booked': True
            }
        )
        HealthScreening.objects.get_or_create(
            member=member,
            slot=slot,
            defaults={
                'status': ScreeningStatus.COMPLETED,
                'notes': 'Vitals cleared, approved for workout.'
            }
        )
        self.stdout.write(self.style.SUCCESS("Screening slot and Completed screening assigned."))

        # 9. Create active enrollment membership for Rahul
        mship, created = Membership.objects.get_or_create(
            member=member,
            fitness_plan=plan_weight_loss,
            defaults={
                'batch': batch_morning,
                'trainer': trainer_john,
                'fee': plan_weight_loss.fee,
                'duration_months': plan_weight_loss.calculated_months,
                'status': MembershipStatus.ACTIVE
            }
        )
        if created:
            Payment.objects.create(
                member=member,
                membership=mship,
                amount=plan_weight_loss.fee,
                payment_status=PaymentStatus.PAID,
                payment_method='UPI'
            )
            self.stdout.write(self.style.SUCCESS("Active membership and Payment logged for Rahul."))

        self.stdout.write(self.style.SUCCESS("Data seeding completed successfully!"))
