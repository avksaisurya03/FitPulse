from django import forms
from django.contrib.auth.models import User
import re
from django.core.exceptions import ValidationError
from .models import Member, Membership
from plans.models import FitnessPlan
from batches.models import BatchSchedule
from trainers.models import FitnessTrainer

class UserForm(forms.ModelForm):
    password = forms.CharField(widget=forms.PasswordInput(attrs={'placeholder': 'Password'}))
    confirm_password = forms.CharField(widget=forms.PasswordInput(attrs={'placeholder': 'Confirm Password'}))

    class Meta:
        model = User
        fields = ['username', 'first_name', 'email', 'password']
        widgets = {
            'username': forms.TextInput(attrs={'placeholder': 'Username'}),
            'first_name': forms.TextInput(attrs={'placeholder': 'First Name'}),
            'email': forms.EmailInput(attrs={'placeholder': 'Email Address'}),
        }

    def clean_email(self):
        email = self.cleaned_data.get("email")
        if email and User.objects.filter(email=email).exists():
            raise forms.ValidationError("Email already exists")
        return email

    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get("password")
        confirm_password = cleaned_data.get("confirm_password")
        if password and confirm_password and password != confirm_password:
            self.add_error('confirm_password', "Passwords do not match")
        if password:
            from django.contrib.auth.password_validation import validate_password
            try:
                validate_password(password)
            except ValidationError as e:
                self.add_error('password', e.messages[0])
        return cleaned_data

class MemberForm(forms.ModelForm):
    class Meta:
        model = Member
        fields = ['phone', 'date_of_birth', 'gender', 'profile_photo', 'health_certificate']
        widgets = {
            'phone': forms.TextInput(attrs={'placeholder': 'Phone Number'}),
            'date_of_birth': forms.DateInput(attrs={'type': 'date', 'placeholder': 'Date of Birth'}),
            'gender': forms.Select(),
            'health_certificate': forms.FileInput(attrs={'class': 'form-control'}),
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
    health_certificate = forms.FileField(
        required=False,
        label="Health Certificate",
        widget=forms.FileInput(attrs={'class': 'form-control'})
    )

    def __init__(self, *args, **kwargs):
        member = kwargs.pop('member', None)
        super().__init__(*args, **kwargs)
        if member and not member.health_certificate:
            self.fields['health_certificate'].required = True
            self.fields['health_certificate'].label = "Health Certificate (Required) *"
            self.fields['health_certificate'].help_text = "Please upload a health certificate to complete enrollment."
