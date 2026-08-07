from django.db import models

class FitnessGoal(models.TextChoices):
    WEIGHT_LOSS = 'Weight Loss', 'Weight Loss'
    MUSCLE_GAIN = 'Muscle Gain', 'Muscle Gain'
    GENERAL = 'General Fitness', 'General Fitness'
    STRENGTH = 'Strength Training', 'Strength Training'
    ENDURANCE = 'Endurance', 'Endurance'
    REHAB = 'Rehabilitation', 'Rehabilitation'
    SENIOR = 'Senior Fitness', 'Senior Fitness'
