from django.db import models

class PlanType(models.TextChoices):
    REGULAR = 'Regular', 'Regular Plan'
    PREMIUM = 'Premium', 'Premium Plan (Personal Trainer)'
