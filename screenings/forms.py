from django import forms
from django.core.exceptions import ValidationError
from django.core.validators import FileExtensionValidator
from core.choices.member import FitnessGoal
from screenings.models import HealthScreening

class HealthScreeningForm(forms.ModelForm):
    class Meta:
        model = HealthScreening
        fields = [
            'height', 'weight', 'goal',
            'has_diabetes', 'diabetes_details',
            'has_asthma', 'asthma_details',
            'has_heart_disease', 'heart_disease_details',
            'has_previous_surgery', 'surgery_details',
            'has_allergies', 'allergy_details',
            'certificate'
        ]
        widgets = {
            'height': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Height in cm (optional)', 'step': '0.1'}),
            'weight': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Weight in kg (optional)', 'step': '0.1'}),
            'goal': forms.Select(attrs={'class': 'form-control'}),
            
            'has_diabetes': forms.CheckboxInput(attrs={'class': 'form-check-input', 'id': 'id_has_diabetes'}),
            'diabetes_details': forms.Textarea(attrs={'class': 'form-control medical-details-textarea', 'placeholder': 'Provide details about diabetes', 'rows': 2, 'style': 'display: none;'}),
            
            'has_asthma': forms.CheckboxInput(attrs={'class': 'form-check-input', 'id': 'id_has_asthma'}),
            'asthma_details': forms.Textarea(attrs={'class': 'form-control medical-details-textarea', 'placeholder': 'Provide details about asthma', 'rows': 2, 'style': 'display: none;'}),
            
            'has_heart_disease': forms.CheckboxInput(attrs={'class': 'form-check-input', 'id': 'id_has_heart_disease'}),
            'heart_disease_details': forms.Textarea(attrs={'class': 'form-control medical-details-textarea', 'placeholder': 'Provide details about heart disease', 'rows': 2, 'style': 'display: none;'}),
            
            'has_previous_surgery': forms.CheckboxInput(attrs={'class': 'form-check-input', 'id': 'id_has_previous_surgery'}),
            'surgery_details': forms.Textarea(attrs={'class': 'form-control medical-details-textarea', 'placeholder': 'Provide details about previous surgery', 'rows': 2, 'style': 'display: none;'}),
            
            'has_allergies': forms.CheckboxInput(attrs={'class': 'form-check-input', 'id': 'id_has_allergies'}),
            'allergy_details': forms.Textarea(attrs={'class': 'form-control medical-details-textarea', 'placeholder': 'Provide details about allergies', 'rows': 2, 'style': 'display: none;'}),
            
            'certificate': forms.FileInput(attrs={'class': 'form-control', 'accept': '.pdf,.jpg,.jpeg,.png', 'required': 'required'})
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Height, weight, and goal are optional in the initial member questionnaire
        self.fields['height'].required = False
        self.fields['weight'].required = False
        self.fields['goal'].required = False
        self.fields['certificate'].required = True

    def clean_height(self):
        height = self.cleaned_data.get('height')
        if height is not None and height <= 0:
            raise ValidationError("Height must be a positive number.")
        return height

    def clean_weight(self):
        weight = self.cleaned_data.get('weight')
        if weight is not None and weight <= 0:
            raise ValidationError("Weight must be a positive number.")
        return weight

    def clean_certificate(self):
        certificate = self.cleaned_data.get('certificate')
        if certificate:
            # Enforce 5MB limit
            max_size = 5 * 1024 * 1024
            if certificate.size > max_size:
                raise ValidationError("File size must be under 5 MB.")
        return certificate

import datetime
from screenings.models import ScreeningSlot

class ScreeningSlotForm(forms.ModelForm):
    class Meta:
        model = ScreeningSlot
        fields = ['date', 'time', 'capacity']
        widgets = {
            'date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'time': forms.TimeInput(attrs={'class': 'form-control', 'type': 'time'}),
            'capacity': forms.NumberInput(attrs={'class': 'form-control', 'min': 1}),
        }

    def clean_date(self):
        date = self.cleaned_data.get('date')
        if date and date < datetime.date.today():
            raise ValidationError("You cannot create a slot in the past.")
        return date

