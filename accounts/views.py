from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout, get_user_model
from django.views import View
from django.contrib import messages
from accounts.forms import UserForm
from members.forms import MemberForm

User = get_user_model()

class UserLoginView(View):
    template_name = 'accounts/login.html'

    def get(self, request, *args, **kwargs):
        if request.user.is_authenticated:
            return redirect('dashboard-redirect')
        return render(request, self.template_name)

    def post(self, request, *args, **kwargs):
        username = request.POST.get('username')
        password = request.POST.get('password')

        if not username or not password:
            messages.error(request, 'Both username and password are required.')
            return render(request, self.template_name)

        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            messages.success(request, f"Welcome back, {user.first_name or user.username}!")
            return redirect('dashboard-redirect')
        else:
            messages.error(request, 'Invalid username or password.')
            
        return render(request, self.template_name)


class UserRegisterView(View):
    template_name = 'accounts/register.html'

    def get(self, request, *args, **kwargs):
        if request.user.is_authenticated:
            return redirect('dashboard-redirect')
        user_form = UserForm()
        member_form = MemberForm()
        return render(request, self.template_name, {
            'user_form': user_form,
            'member_form': member_form
        })

    def post(self, request, *args, **kwargs):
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

        return render(request, self.template_name, {
            'user_form': user_form,
            'member_form': member_form
        })


class UserLogoutView(View):
    def get(self, request, *args, **kwargs):
        logout(request)
        messages.success(request, "Logged out successfully.")
        return redirect("login")

    def post(self, request, *args, **kwargs):
        logout(request)
        messages.success(request, "Logged out successfully.")
        return redirect("login")
