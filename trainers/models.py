from django.db import models
from django.conf import settings
from core.models import SoftDeleteModel

class FitnessTrainer(SoftDeleteModel):
    TRAINER_TYPES = [
        ('Regular', 'Regular Trainer'),
        ('Personal', 'Personal Trainer'),
    ]
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name='trainer')
    trainer_name = models.CharField(max_length=100)
    qualification = models.CharField(max_length=200)
    experience = models.PositiveIntegerField(help_text="Experience in Years")
    specialization = models.CharField(max_length=100)
    trainer_type = models.CharField(max_length=20, choices=TRAINER_TYPES, default='Regular')
    profile_photo = models.ImageField(upload_to="trainers/", blank=True, null=True)

    def __str__(self):
        return self.trainer_name

class TrainerRemark(models.Model):
    member = models.ForeignKey('members.Member', on_delete=models.CASCADE, related_name='remarks')
    trainer = models.ForeignKey(FitnessTrainer, on_delete=models.CASCADE, related_name='remarks')
    remark = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Remark by {self.trainer} for {self.member} on {self.created_at.date()}"
