from django.db import models
from django.conf import settings
from core.choices.membership import MembershipStatus
from core.choices.member import FitnessGoal
from core.models import SoftDeleteModel
from .managers import MembershipManager
from core.choices.screening import ScreeningStatus

class Member(SoftDeleteModel):
    GENDER_CHOICES = [
        ('Male', 'Male'),
        ('Female', 'Female'),
        ('Other', 'Other'),
    ]

    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='member')
    phone = models.CharField(max_length=15)
    date_of_birth = models.DateField(null=True, blank=True)
    gender = models.CharField(max_length=10, choices=GENDER_CHOICES, null=True, blank=True)
    join_date = models.DateField(auto_now_add=True)
    profile_photo = models.ImageField(upload_to="members/", blank=True, null=True)
    fitness_goal = models.CharField(max_length=30, choices=FitnessGoal.choices, null=True, blank=True)
    blood_group = models.CharField(max_length=5, null=True, blank=True, help_text="e.g., A+, O-, B+")
    emergency_contact = models.CharField(max_length=15, null=True, blank=True,help_text="Emergency contact")
    
    # Advanced metrics & QR code token
    qr_token = models.CharField(max_length=64, unique=True, null=True, blank=True)
    weight = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True, help_text="Weight in kg")
    height = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True, help_text="Height in cm")
    bmi = models.DecimalField(max_digits=4, decimal_places=1, null=True, blank=True, help_text="Body Mass Index")
    fitness_goal = models.CharField(max_length=30, choices=FitnessGoal.choices, null=True, blank=True)

    @property
    def health_certificate(self):
        
        screening = self.health_screenings.filter(status=ScreeningStatus.COMPLETED).order_by('-id').first()
        if screening and screening.certificate:
            return screening.certificate
        screening = self.health_screenings.exclude(certificate='').order_by('-id').first()
        if screening and screening.certificate:
            return screening.certificate
        return None

    @property
    def age(self):
        import datetime
        if self.date_of_birth:
            today = datetime.date.today()
            return today.year - self.date_of_birth.year - ((today.month, today.day) < (self.date_of_birth.month, self.date_of_birth.day))
        return None

    def save(self, *args, **kwargs):
        if not self.qr_token:
            import secrets
            self.qr_token = f"FITPULSE-{secrets.token_hex(4).upper()}"
        super().save(*args, **kwargs)

    @property
    def profile_completion(self):
        # Calculate completion percentage based on fields filled by the member
        fields = ['phone', 'gender', 'profile_photo', 'height', 'weight', 'date_of_birth', 'fitness_goal']
        filled = sum(1 for field in fields if getattr(self, field))
        return int((filled / len(fields)) * 100)

    def __str__(self):
        return f"{self.user.first_name or self.user.username}"

class Membership(SoftDeleteModel):
    member = models.ForeignKey(Member, on_delete=models.CASCADE, related_name='memberships')
    fitness_plan = models.ForeignKey('plans.FitnessPlan', on_delete=models.CASCADE, related_name='memberships')
    batch = models.ForeignKey('batches.BatchSchedule', on_delete=models.SET_NULL, null=True, blank=True, related_name='memberships')
    trainer = models.ForeignKey('trainers.FitnessTrainer', on_delete=models.SET_NULL, null=True, blank=True, related_name='memberships')
    start_date = models.DateField(auto_now_add=True)
    duration_months = models.PositiveIntegerField(default=1)
    fee = models.PositiveIntegerField()
    status = models.CharField(
        max_length=20, 
        choices=MembershipStatus.choices, 
        default=MembershipStatus.PENDING
    )

    objects = MembershipManager()

    @property
    def end_date(self):
        import datetime
        year = self.start_date.year + (self.start_date.month + self.duration_months - 1) // 12
        month = (self.start_date.month + self.duration_months - 1) % 12 + 1
        day = min(self.start_date.day, [31, 29 if year % 4 == 0 and (year % 100 != 0 or year % 400 == 0) else 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31][month-1])
        return datetime.date(year, month, day)

    @property
    def days_remaining(self):
        import datetime
        today = datetime.date.today()
        end = self.end_date
        if today >= end:
            return 0
        return (end - today).days

    @property
    def progress_percentage(self):
        import datetime
        today = datetime.date.today()
        start = self.start_date
        end = self.end_date
        total_days = (end - start).days
        if total_days <= 0:
            return 100
        elapsed_days = (today - start).days
        if elapsed_days < 0:
            return 0
        if elapsed_days >= total_days:
            return 100
        return int((elapsed_days / total_days) * 100)

    def __str__(self):
        return f"{self.member} - {self.fitness_plan.plan_name} ({self.get_status_display()})"
