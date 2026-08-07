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
        fields = ['phone', 'date_of_birth', 'gender', 'profile_photo']
        widgets = {
            'phone': forms.TextInput(attrs={'placeholder': 'Phone Number'}),
            'date_of_birth': forms.DateInput(attrs={'type': 'date', 'placeholder': 'Date of Birth'}),
            'gender': forms.Select(),
        }

    def clean_phone(self):
        phone = self.cleaned_data.get('phone')
        if phone:
            phone = phone.strip()
            if not re.match(r'^\+?\d{10,15}$', phone):
                raise forms.ValidationError("Enter a valid phone number (10 to 15 digits, e.g. +919876543210).")
        return phone

class EnrollmentForm(forms.Form):
    payment_method = forms.ChoiceField(
        choices=[('UPI', 'UPI'), ('Card', 'Card'), ('Net Banking', 'Net Banking'), ('Cash', 'Cash')],
        widget=forms.Select(attrs={'class': 'form-control'})
    )

    def __init__(self, *args, **kwargs):
        member = kwargs.pop('member', None)
        super().__init__(*args, **kwargs)
