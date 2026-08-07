from django.db import models

class UserRole(models.TextChoices):
    ADMIN = 'ADMIN', 'Admin'
    TRAINER = 'TRAINER', 'Trainer'
    MEMBER = 'MEMBER', 'Member'
