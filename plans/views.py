from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView
from django.contrib.messages.views import SuccessMessageMixin
from django.contrib import messages
from django.urls import reverse_lazy
from .models import FitnessPlan
from .forms import FitnessPlanForm
from workouts.models import WorkoutCategory
from accounts.views import StaffRequiredMixin

# Fitness Plan Views
class FitnessPlanListView(ListView):
    model = FitnessPlan
    template_name = "plan_home.html"
    context_object_name = "plans"
    ordering = ["plan_name"]

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        if self.request.user.is_authenticated and not self.request.user.is_staff:
            from members.models import Membership, Member
            member, created = Member.objects.get_or_create(user=self.request.user)
            context['enrolled_plan_ids'] = list(
                Membership.objects.filter(member=member, status='Active').values_list('fitness_plan_id', flat=True)
            )
        else:
            context['enrolled_plan_ids'] = []
        return context

class FitnessPlanDetailView(DetailView):
    model = FitnessPlan
    template_name = "plan_detail.html"
    context_object_name = "plan"

class FitnessPlanCreateView(StaffRequiredMixin, SuccessMessageMixin, CreateView):
    model = FitnessPlan
    template_name = "plan_create.html"
    form_class = FitnessPlanForm
    success_url = reverse_lazy("plan-home")
    success_message = "Fitness Plan '%(plan_name)s' was created successfully."

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['workout_categories_list'] = WorkoutCategory.objects.all()
        return context

class FitnessPlanUpdateView(StaffRequiredMixin, SuccessMessageMixin, UpdateView):
    model = FitnessPlan
    template_name = "plan_update.html"
    form_class = FitnessPlanForm
    success_url = reverse_lazy("plan-home")
    success_message = "Fitness Plan '%(plan_name)s' was updated successfully."

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['workout_categories_list'] = WorkoutCategory.objects.all()
        return context

class FitnessPlanDeleteView(StaffRequiredMixin, DeleteView):
    model = FitnessPlan
    template_name = "plan_delete.html"
    success_url = reverse_lazy("plan-home")

    def delete(self, request, *args, **kwargs):
        plan = self.get_object()
        messages.success(self.request, f"Fitness Plan '{plan.plan_name}' was deleted successfully.")
        return super().delete(request, *args, **kwargs)
