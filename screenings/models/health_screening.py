from django.db import models
from django.core.validators import FileExtensionValidator
from core.choices.screening import ScreeningStatus
from core.choices.member import FitnessGoal
from ..managers import ScreeningManager

class HealthScreening(models.Model):
    member = models.ForeignKey(
        'members.Member', 
        on_delete=models.CASCADE, 
        related_name='health_screenings'
    )
    slot = models.OneToOneField(
        'screenings.ScreeningSlot', 
        on_delete=models.CASCADE, 
        related_name='screening_booking'
    )
    status = models.CharField(
        max_length=20, 
        choices=ScreeningStatus.choices, 
        default=ScreeningStatus.PENDING
    )
    
    # Snapshot of questionnaire
    height = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True, help_text="Height in cm")
    weight = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True, help_text="Weight in kg")
    goal = models.CharField(max_length=30, choices=FitnessGoal.choices, null=True, blank=True)
    
    # Medical details
    has_diabetes = models.BooleanField(default=False)
    diabetes_details = models.TextField(blank=True)
    
    has_asthma = models.BooleanField(default=False)
    asthma_details = models.TextField(blank=True)
    
    has_heart_disease = models.BooleanField(default=False)
    heart_disease_details = models.TextField(blank=True)
    
    has_previous_surgery = models.BooleanField(default=False)
    surgery_details = models.TextField(blank=True)
    
    has_allergies = models.BooleanField(default=False)
    allergy_details = models.TextField(blank=True)
    
    # Required health certificate
    certificate = models.FileField(
        upload_to='screening_certificates/',
        blank=True,
        null=True,
        validators=[FileExtensionValidator(['pdf', 'jpg', 'jpeg', 'png'])]
    )
    
    trainer_notes = models.TextField(blank=True, null=True)
    screening_date = models.DateTimeField(auto_now_add=True)

    objects = ScreeningManager()

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        if self.status == ScreeningStatus.COMPLETED:
            member = self.member
            member.height = self.height
            member.weight = self.weight
            if self.height and self.weight:
                height_m = self.height / 100
                if height_m > 0:
                    member.bmi = round(self.weight / (height_m ** 2), 1)
            member.fitness_goal = self.goal
            member.save()

    def __str__(self):
        return f"{self.member} - {self.slot.date} ({self.get_status_display()})"
