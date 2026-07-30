from django.db import models
from django.contrib.auth.models import User

# Create your models here.

class FitnessTrainer(models.Model):
    TRAINER_TYPES = [
        ('Regular', 'Regular Trainer'),
        ('Personal', 'Personal Trainer'),
    ]
    user = models.OneToOneField(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='trainer')
    trainer_name = models.CharField(max_length=100)
    qualification = models.CharField(max_length=200)
    experience = models.PositiveIntegerField(help_text="Experience in Years")
    specialization = models.CharField(max_length=100)
    trainer_type = models.CharField(max_length=20, choices=TRAINER_TYPES, default='Regular')
    profile_photo = models.ImageField(upload_to="trainers/", blank=True, null=True)

    def __str__(self):
        return self.trainer_name
