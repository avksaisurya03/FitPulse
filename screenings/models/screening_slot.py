from django.db import models

class ScreeningSlot(models.Model):
    date = models.DateField()
    time = models.TimeField()
    capacity = models.PositiveIntegerField(default=1)
    trainer = models.ForeignKey(
        'trainers.FitnessTrainer', 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True, 
        related_name='screening_slots'
    )
    is_booked = models.BooleanField(default=False)

    def __str__(self):
        trainer_name = self.trainer.trainer_name if self.trainer else "Unassigned"
        return f"{self.date} at {self.time.strftime('%I:%M %p')} ({trainer_name})"
