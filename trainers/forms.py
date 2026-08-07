from django import forms
from django.contrib.auth import get_user_model
from django.db import models
from .models import FitnessTrainer

User = get_user_model()

class FitnessTrainerForm(forms.ModelForm):
    # Optional fields to create a new user account on the fly
    create_new_user = forms.BooleanField(
        required=False, 
        initial=False, 
        label="Create new user login credentials?",
        help_text="Check this box to automatically create a login account for this trainer."
    )
    username = forms.CharField(
        required=False, 
        label="New Username",
        widget=forms.TextInput(attrs={'placeholder': 'e.g. babu_coach'})
    )
    email = forms.EmailField(
        required=False, 
        label="New Email Address",
        widget=forms.EmailInput(attrs={'placeholder': 'e.g. babu@fitpulse.com'})
    )
    password = forms.CharField(
        required=False, 
        label="New Password",
        widget=forms.PasswordInput(attrs={'placeholder': 'Enter temporary password'})
    )

    class Meta:
        model = FitnessTrainer
        fields = ["user", "trainer_name", "qualification", "experience", "specialization", "trainer_type", "profile_photo"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Filter user list to only show trainers who are not already linked to another FitnessTrainer profile
        if self.instance and self.instance.pk:
            self.fields['user'].queryset = User.objects.filter(role='TRAINER').filter(
                models.Q(trainer__isnull=True) | models.Q(trainer=self.instance)
            )
        else:
            self.fields['user'].queryset = User.objects.filter(role='TRAINER').filter(
                trainer__isnull=True
            )
        self.fields['user'].required = False
        self.fields['user'].label = "Link to Existing User Account"
        
        # Apply standard styles
        for name, field in self.fields.items():
            if name != 'create_new_user' and not isinstance(field.widget, forms.CheckboxInput):
                existing_css = field.widget.attrs.get('class', '')
                field.widget.attrs['class'] = f"{existing_css} form-control".strip()

    def clean(self):
        cleaned_data = super().clean()
        create_new = cleaned_data.get('create_new_user')
        link_user = cleaned_data.get('user')

        if create_new:
            if link_user:
                raise forms.ValidationError("You cannot both link an existing account and create a new one.")
                
            username = cleaned_data.get('username')
            email = cleaned_data.get('email')
            password = cleaned_data.get('password')
            
            if not username or not email or not password:
                raise forms.ValidationError("Please fill out Username, Email, and Password to create new credentials.")
                
            if User.objects.filter(username=username).exists():
                self.add_error('username', "This username is already taken.")
        return cleaned_data

    def save(self, commit=True):
        trainer = super().save(commit=False)
        create_new = self.cleaned_data.get('create_new_user')
        
        if create_new:
            username = self.cleaned_data.get('username')
            email = self.cleaned_data.get('email')
            password = self.cleaned_data.get('password')
            
            # Create the User account with Trainer role
            user = User.objects.create_user(
                username=username,
                email=email,
                password=password,
                role='TRAINER'
            )
            trainer.user = user

        if commit:
            trainer.save()
        return trainer
