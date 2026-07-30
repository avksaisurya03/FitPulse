from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView
from django.contrib.messages.views import SuccessMessageMixin
from django.contrib import messages
from django.urls import reverse_lazy
from .models import BatchSchedule
from .forms import BatchScheduleForm
from accounts.views import StaffRequiredMixin

class BatchScheduleListView(StaffRequiredMixin, ListView):
    model = BatchSchedule
    template_name = "batch_home.html"
    context_object_name = "batches"
    ordering = ["start_date"]


class BatchScheduleDetailView(StaffRequiredMixin, DetailView):
    model = BatchSchedule
    template_name = "batch_detail.html"
    context_object_name = "batch"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        batch = self.get_object()
        context['active_memberships'] = batch.memberships.filter(status='Active').select_related(
            'member__user', 'trainer'
        )
        return context


class BatchScheduleCreateView(StaffRequiredMixin, SuccessMessageMixin, CreateView):
    model = BatchSchedule
    template_name = "batch_create.html"
    form_class = BatchScheduleForm
    success_url = reverse_lazy("batch-home")
    success_message = "Batch '%(batch_name)s' was created successfully."


class BatchScheduleUpdateView(StaffRequiredMixin, SuccessMessageMixin, UpdateView):
    model = BatchSchedule
    template_name = "batch_update.html"
    form_class = BatchScheduleForm
    success_url = reverse_lazy("batch-home")
    success_message = "Batch '%(batch_name)s' was updated successfully."


class BatchScheduleDeleteView(StaffRequiredMixin, DeleteView):
    model = BatchSchedule
    template_name = "batch_delete.html"
    success_url = reverse_lazy("batch-home")

    def delete(self, request, *args, **kwargs):
        batch = self.get_object()
        messages.success(self.request, f"Batch '{batch.batch_name}' was deleted successfully.")
        return super().delete(request, *args, **kwargs)