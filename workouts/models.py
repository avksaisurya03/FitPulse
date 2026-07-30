from django.db import models

# Create your models here.
class WorkoutCategory(models.Model):
    name = models.CharField(max_length=100)
    duration = models.PositiveIntegerField(help_text="Duration in Hours")
    description = models.TextField()
    
    def __str__(self):
        return self.name

class Exercise(models.Model):
    category = models.ForeignKey(WorkoutCategory, on_delete=models.CASCADE, related_name='exercises')
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True, null=True)

    def __str__(self):
        return f"{self.name} ({self.category.name})"
