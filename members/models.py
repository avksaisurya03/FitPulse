from django.db import models
from django.contrib.auth.models import User
from plans.models import FitnessPlan
from batches.models import BatchSchedule
from trainers.models import FitnessTrainer

class Member(models.Model):
    GENDER_CHOICES = [
        ('Male', 'Male'),
        ('Female', 'Female'),
        ('Other', 'Other'),
    ]

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='member')
    phone = models.CharField(max_length=15)
    date_of_birth = models.DateField(null=True, blank=True)
    gender = models.CharField(max_length=10, choices=GENDER_CHOICES, null=True, blank=True)
    join_date = models.DateField(auto_now_add=True)
    profile_photo = models.ImageField(upload_to="members/", blank=True, null=True)
    health_certificate = models.FileField(upload_to="health_certificates/", blank=True, null=True)
    
    # Advanced metrics & QR code token
    qr_token = models.CharField(max_length=64, unique=True, null=True, blank=True)
    weight = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True, help_text="Weight in kg")
    height = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True, help_text="Height in cm")

    @property
    def bmi(self):
        if self.weight and self.height:
            height_m = self.height / 100
            if height_m > 0:
                return round(self.weight / (height_m ** 2), 1)
        return None

    def save(self, *args, **kwargs):
        if not self.qr_token:
            import secrets
            self.qr_token = f"FITPULSE-{secrets.token_hex(4).upper()}"
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.user.first_name or self.user.username}"

class Membership(models.Model):
    STATUS_CHOICES = [
        ('Pending', 'Pending'),
        ('Active', 'Active'),
        ('Expired', 'Expired'),
        ('Cancelled', 'Cancelled'),
        ('Frozen', 'Frozen'),
    ]

    member = models.ForeignKey(Member, on_delete=models.CASCADE, related_name='memberships')
    fitness_plan = models.ForeignKey(FitnessPlan, on_delete=models.CASCADE, related_name='memberships')
    batch = models.ForeignKey(BatchSchedule, on_delete=models.SET_NULL, null=True, blank=True, related_name='memberships')
    trainer = models.ForeignKey(FitnessTrainer, on_delete=models.SET_NULL, null=True, blank=True, related_name='memberships')
    start_date = models.DateField(auto_now_add=True)
    duration_months = models.PositiveIntegerField(default=1)
    fee = models.PositiveIntegerField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Pending')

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
        return f"{self.member} - {self.fitness_plan.plan_name} ({self.status})"

class Payment(models.Model):
    STATUS_CHOICES = [
        ("Paid", "Paid"),
        ("Pending", "Pending"),
        ("Failed", "Failed")
    ]

    PAYMENT_METHOD_CHOICES = [
        ('UPI', 'UPI'),
        ('Card', 'Card'),
        ('Net Banking', 'Net Banking'),
        ('Cash', 'Cash')
    ]

    member = models.ForeignKey(Member, on_delete=models.CASCADE, related_name='payments')
    membership = models.ForeignKey(Membership, on_delete=models.SET_NULL, null=True, blank=True, related_name='payments')
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    payment_date = models.DateTimeField(auto_now_add=True)
    payment_method = models.CharField(max_length=50, choices=PAYMENT_METHOD_CHOICES, default='UPI')  
    payment_status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Paid')

    def __str__(self):
        return f"{self.member} - ₹{self.amount} - {self.payment_status} ({self.payment_method})"

class ScreeningSlot(models.Model):
    date = models.DateField()
    time = models.TimeField()
    trainer = models.ForeignKey(FitnessTrainer, on_delete=models.SET_NULL, null=True, blank=True, related_name='screening_slots')
    is_booked = models.BooleanField(default=False)

    def __str__(self):
        trainer_name = self.trainer.trainer_name if self.trainer else "Unassigned"
        return f"{self.date} at {self.time.strftime('%I:%M %p')} ({trainer_name})"

class HealthScreening(models.Model):
    STATUS_CHOICES = [
        ('Booked', 'Booked'),
        ('Approved', 'Approved'),
        ('Completed', 'Completed'),
        ('Rejected', 'Rejected'),
    ]
    member = models.ForeignKey(Member, on_delete=models.CASCADE, related_name='health_screenings')
    slot = models.OneToOneField(ScreeningSlot, on_delete=models.CASCADE, related_name='screening_booking')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Booked')
    notes = models.TextField(blank=True, null=True)

    def __str__(self):
        return f"{self.member} - {self.slot.date} ({self.status})"

class TrainerRemark(models.Model):
    member = models.ForeignKey(Member, on_delete=models.CASCADE, related_name='remarks')
    trainer = models.ForeignKey(FitnessTrainer, on_delete=models.CASCADE, related_name='remarks')
    remark = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Remark by {self.trainer} for {self.member} on {self.created_at.date()}"

class Attendance(models.Model):
    STATUS_CHOICES = [
        ('Present', 'Present'),
        ('Late', 'Late'),
        ('Absent', 'Absent'),
    ]
    member = models.ForeignKey(Member, on_delete=models.CASCADE, related_name='attendances')
    trainer = models.ForeignKey(FitnessTrainer, on_delete=models.CASCADE, related_name='attendances')
    batch = models.ForeignKey(BatchSchedule, on_delete=models.CASCADE, related_name='attendances')
    attendance_date = models.DateField(auto_now_add=True)
    check_in_time = models.TimeField(auto_now_add=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="Present")

    def __str__(self):
        return f"{self.member} - {self.attendance_date} ({self.status})"
