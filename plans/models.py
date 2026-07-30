from django.db import models
from workouts.models import WorkoutCategory
from trainers.models import FitnessTrainer

class FitnessPlan(models.Model):
    PLAN_TYPES = [
        ('Regular', 'Regular Plan'),
        ('Premium', 'Premium Plan (Personal Trainer)'),
    ]
    plan_name = models.CharField(max_length=100)
    plan_type = models.CharField(max_length=10, choices=PLAN_TYPES, default='Regular')
    description = models.TextField()
    fee = models.PositiveIntegerField(help_text="Fee in ₹")
    duration = models.PositiveIntegerField(help_text="Total Duration (Hours)")
    workout_categories = models.ManyToManyField(WorkoutCategory, related_name="plans")
    trainers = models.ManyToManyField(FitnessTrainer, related_name="plans")
    plan_image = models.ImageField(upload_to="plans/", blank=True, null=True)
    pdf_brochure = models.FileField(upload_to="brochures/", blank=True, null=True)

    @property
    def hours_per_day(self):
        return 2.0 if self.plan_type == 'Premium' else 1.5

    @property
    def days_per_week(self):
        return 4 if self.plan_type == 'Premium' else 6

    @property
    def calculated_training_days(self):
        hours = self.duration
        h_per_day = self.hours_per_day
        if hours > 0:
            return round(hours / h_per_day, 1)
        return 0

    @property
    def calculated_weeks(self):
        days = self.calculated_training_days
        d_per_week = self.days_per_week
        if days > 0:
            return round(days / d_per_week, 1)
        return 0

    @property
    def calculated_months(self):
        weeks = self.calculated_weeks
        if weeks > 0:
            return round(weeks / 4.33, 1)
        return 0

    def __str__(self):
        return self.plan_name


from django.db.models.signals import m2m_changed, post_save
from django.dispatch import receiver

@receiver(m2m_changed, sender=FitnessPlan.workout_categories.through)
def update_plan_duration_m2m(sender, instance, action, **kwargs):
    if action in ["post_add", "post_remove", "post_clear"]:
        total = sum(cat.duration for cat in instance.workout_categories.all())
        if instance.duration != total:
            instance.duration = total
            instance.save(update_fields=['duration'])

@receiver(post_save, sender=WorkoutCategory)
def update_plans_on_workout_duration_change(sender, instance, **kwargs):
    for plan in instance.plans.all():
        total = sum(cat.duration for cat in plan.workout_categories.all())
        if plan.duration != total:
            plan.duration = total
            plan.save(update_fields=['duration'])
