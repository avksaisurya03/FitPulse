from django import forms
from .models import FitnessPlan
from workouts.models import WorkoutCategory
from trainers.models import FitnessTrainer

class FitnessPlanForm(forms.ModelForm):
    class Meta:
        model = FitnessPlan
        fields = [
            "plan_name", "plan_type", "description", "fee",
            "workout_categories", "trainers", "plan_image", "pdf_brochure"
        ]
        widgets = {
            'workout_categories': forms.CheckboxSelectMultiple(),
            'trainers': forms.CheckboxSelectMultiple(),
        }
