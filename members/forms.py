from django import forms
import re
from django.core.exceptions import ValidationError
from .models import Member, Membership
from plans.models import FitnessPlan
from batches.models import BatchSchedule
from trainers.models import FitnessTrainer

class MemberForm(forms.ModelForm):
    class Meta:
        model = Member
        fields = [
            'phone',
            'date_of_birth',
            'gender',
            'blood_group',
            'emergency_contact',
            'profile_photo'
        ]

        widgets = {
            'phone': forms.TextInput(attrs={'placeholder': 'Phone Number'}),
            'date_of_birth': forms.DateInput(
                attrs={'type': 'date'}
            ),
            'gender': forms.Select(),

            'blood_group': forms.Select(
                choices=[
                    ('', 'Select Blood Group'),
                    ('A+', 'A+'),
                    ('A-', 'A-'),
                    ('B+', 'B+'),
                    ('B-', 'B-'),
                    ('AB+', 'AB+'),
                    ('AB-', 'AB-'),
                    ('O+', 'O+'),
                    ('O-', 'O-'),
                ]
            ),

            'emergency_contact': forms.TextInput(
                attrs={'placeholder': 'Emergency Contact Number'}
            ),
        }


    def clean_phone(self):
        phone = self.cleaned_data.get('phone')
        if phone:
            phone = phone.strip()
            if not re.match(r'^\+?\d{10,15}$', phone):
                raise forms.ValidationError("Enter a valid phone number (10 to 15 digits, e.g. +919876543210).")
        return phone

    def clean_emergency_contact(self):
        emergency_contact = self.cleaned_data.get('emergency_contact')

        if emergency_contact:
            emergency_contact = emergency_contact.strip()

            if not re.match(r'^\+?\d{10,15}$', emergency_contact):
                raise forms.ValidationError(
                    "Enter a valid emergency contact number.")

        return emergency_contact
    

class EnrollmentForm(forms.Form):
    payment_method = forms.ChoiceField(
        choices=[('UPI', 'UPI'), ('Card', 'Card'), ('Net Banking', 'Net Banking'), ('Cash', 'Cash')],
        widget=forms.Select(attrs={'class': 'form-control'})
    )

    def __init__(self, *args, **kwargs):
        member = kwargs.pop('member', None)
        super().__init__(*args, **kwargs)
