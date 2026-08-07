from django.db import models
from core.choices.plan import PlanType

class BatchSchedule(models.Model):
    batch_name = models.CharField(max_length=100)
    fitness_plan = models.ForeignKey('plans.FitnessPlan', on_delete=models.CASCADE, related_name="batches")
    trainer = models.ForeignKey('trainers.FitnessTrainer', on_delete=models.SET_NULL, null=True, blank=True, related_name="batches")
    start_date = models.DateField()
    end_date = models.DateField(null=True, blank=True)
    timing = models.CharField(max_length=100, help_text="e.g. 6:00 AM – 7:30 AM")
    days = models.CharField(max_length=100, help_text="e.g. Monday – Saturday")
    max_members = models.PositiveIntegerField(help_text="Maximum Members")

    @property
    def total_hours(self):
        if self.fitness_plan:
            return sum(cat.duration for cat in self.fitness_plan.workout_categories.all())
        return 0

    @property
    def is_premium_batch(self):
        if self.fitness_plan:
            return self.fitness_plan.plan_type == PlanType.PREMIUM
        return False

    @property
    def hours_per_day(self):
        return 2.0 if self.is_premium_batch else 1.5

    @property
    def days_per_week(self):
        return 4 if self.is_premium_batch else 6

    @property
    def calculated_training_days(self):
        hours = self.total_hours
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

    @property
    def batch_duration_days(self):
        if self.start_date and self.end_date:
            return (self.end_date - self.start_date).days
        return 0

    @property
    def completion_percentage(self):
        import datetime
        if not self.start_date or not self.end_date:
            return 0
        today = datetime.date.today()
        total = (self.end_date - self.start_date).days
        if total <= 0:
            return 100
        elapsed = (today - self.start_date).days
        if elapsed < 0:
            return 0
        if elapsed >= total:
            return 100
        return int((elapsed / total) * 100)

    def __str__(self):
        return f"{self.batch_name} - {self.fitness_plan.plan_name}"