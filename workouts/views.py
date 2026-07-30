from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView
from django.contrib.messages.views import SuccessMessageMixin
from django.contrib import messages
from django.urls import reverse_lazy
from django.shortcuts import get_object_or_404

from .models import WorkoutCategory, Exercise
from .forms import ExerciseForm
from accounts.views import StaffRequiredMixin

class WorkoutCategoryListView(ListView):
    model = WorkoutCategory
    template_name = "workout_home.html"
    context_object_name = "categories"
    ordering = ["name"]

class WorkoutCategoryDetailView(DetailView):
    model = WorkoutCategory
    template_name = "workout_detail.html"
    context_object_name = "category"

class WorkoutCategoryCreateView(StaffRequiredMixin, SuccessMessageMixin, CreateView):
    model = WorkoutCategory
    template_name = "workout_create.html"
    fields = ["name", "duration", "description"]
    success_url = reverse_lazy("workout-home")
    success_message = "Workout Category '%(name)s' was created successfully."

class WorkoutCategoryUpdateView(StaffRequiredMixin, SuccessMessageMixin, UpdateView):
    model = WorkoutCategory
    template_name = "workout_update.html"
    fields = ["name", "duration", "description"]
    success_url = reverse_lazy("workout-home")
    success_message = "Workout Category '%(name)s' was updated successfully."

class WorkoutCategoryDeleteView(StaffRequiredMixin, DeleteView):
    model = WorkoutCategory
    template_name = "workout_delete.html"
    success_url = reverse_lazy("workout-home")

    def delete(self, request, *args, **kwargs):
        category = self.get_object()
        messages.success(self.request, f"Workout Category '{category.name}' was deleted successfully.")
        return super().delete(request, *args, **kwargs)

class ExerciseCreateView(StaffRequiredMixin, SuccessMessageMixin, CreateView):
    model = Exercise
    form_class = ExerciseForm
    template_name = "exercise_create.html"
    success_message = "Exercise '%(name)s' was added successfully."

    def form_valid(self, form):
        category_id = self.kwargs.get("category_id")
        form.instance.category = get_object_or_404(WorkoutCategory, id=category_id)
        return super().form_valid(form)

    def get_success_url(self):
        return reverse_lazy("workout-home")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['category'] = get_object_or_404(WorkoutCategory, id=self.kwargs.get("category_id"))
        return context

class ExerciseDeleteView(StaffRequiredMixin, DeleteView):
    model = Exercise
    template_name = "workout_delete.html"
    success_url = reverse_lazy("workout-home")

    def delete(self, request, *args, **kwargs):
        exercise = self.get_object()
        messages.success(self.request, f"Exercise '{exercise.name}' was removed successfully.")
        return super().delete(request, *args, **kwargs)