from django import forms
from .models import BatchSchedule

class BatchScheduleForm(forms.ModelForm):
    class Meta:
        model = BatchSchedule
        fields = ['fitness_plan', 'trainer', 'batch_name', 'start_date', 'end_date', 'timing', 'days', 'max_members']
        widgets = {
            'trainer': forms.Select(attrs={'class': 'form-control'}),
            'start_date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'end_date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'timing': forms.TextInput(attrs={'placeholder': 'e.g. 6:00 AM – 7:30 AM'}),
            'days': forms.TextInput(attrs={'placeholder': 'e.g. Monday – Saturday'}),
        }