from django import forms
from .models import Exercise

class ExerciseForm(forms.ModelForm):
    class Meta:
        model = Exercise
        fields = ["name", "description"]
        widgets = {
            'name': forms.TextInput(attrs={'placeholder': 'e.g. Treadmill'}),
            'description': forms.Textarea(attrs={'placeholder': 'e.g. 15 minutes incline interval training for cardio endurance.', 'rows': 4}),
        }
