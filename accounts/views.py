from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.urls import reverse
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from members.forms import UserForm, MemberForm

class StaffRequiredMixin(LoginRequiredMixin, UserPassesTestMixin):
    def test_func(self):
        return self.request.user.is_authenticated and self.request.user.is_staff

def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard-redirect')

    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        if not username or not password:
            messages.error(request, 'Both username and password are required.')
            return render(request, 'accounts/login.html')

        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            messages.success(request, f"Welcome back, {user.first_name or user.username}!")
            return redirect('dashboard-redirect')
        else:
            messages.error(request, 'Invalid username or password.')

    return render(request, 'accounts/login.html')

def register_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard-redirect')

    if request.method == 'POST':
        user_form = UserForm(request.POST)
        member_form = MemberForm(request.POST, request.FILES)

        if user_form.is_valid() and member_form.is_valid():
            
            user = user_form.save(commit=False)
            user.set_password(user_form.cleaned_data['password'])
            user.save()

            member = member_form.save(commit=False)
            member.user = user
            member.save()

            login(request, user)
            messages.success(request, "Registration successful! Welcome to FitPulse.")
            return redirect('dashboard-redirect')
    else:
        user_form = UserForm()
        member_form = MemberForm()

    return render(request, 'accounts/register.html', {
        'user_form': user_form,
        'member_form': member_form
    })

def logout_view(request):
    logout(request)
    messages.success(request, "Logged out successfully.")
    return redirect("login")

@login_required(login_url="login")
def dashboard_view(request):
    return redirect('dashboard-redirect')
