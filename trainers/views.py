import datetime
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView
from django.contrib.messages.views import SuccessMessageMixin
from django.contrib import messages
from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse_lazy
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from django.db.models import Q

from .models import FitnessTrainer
from core.mixins import StaffRequiredMixin
from members.models import Member, Membership
from trainers.models import TrainerRemark
from attendance.models import Attendance
from screenings.models import HealthScreening
from batches.models import BatchSchedule
from core.choices.membership import MembershipStatus

class TrainerListView(ListView):
    model = FitnessTrainer
    template_name = "trainer_home.html"
    context_object_name = "trainers"
    ordering = ["trainer_name"]
    
class TrainerDetailView(DetailView):
    model = FitnessTrainer
    template_name = "trainer_detail.html"
    context_object_name = "trainer"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        trainer = self.get_object()
        context['active_memberships'] = trainer.memberships.filter(status='ACTIVE').select_related('member__user', 'batch', 'fitness_plan')
        context['plans'] = trainer.plans.all()
        return context

from trainers.forms import FitnessTrainerForm

class TrainerCreateView(StaffRequiredMixin, SuccessMessageMixin, CreateView):
    model = FitnessTrainer
    template_name = "trainer_create.html"
    form_class = FitnessTrainerForm
    success_url = reverse_lazy("trainer-home")
    success_message = "Trainer '%(trainer_name)s' was created successfully."

class TrainerUpdateView(StaffRequiredMixin, SuccessMessageMixin, UpdateView):
    model = FitnessTrainer
    template_name = "trainer_update.html"
    form_class = FitnessTrainerForm
    success_url = reverse_lazy("trainer-home")
    success_message = "Trainer '%(trainer_name)s' was updated successfully."

class TrainerDeleteView(StaffRequiredMixin, DeleteView):
    model = FitnessTrainer
    template_name = "trainer_delete.html"
    success_url = reverse_lazy("trainer-home")

    def delete(self, request, *args, **kwargs):
        trainer = self.get_object()
        messages.success(self.request, f"Trainer '{trainer.trainer_name}' was deleted successfully.")
        return super().delete(request, *args, **kwargs)


from django.views import View
from core.services import TrainerDashboardService

class TrainerDashboardView(View):
    def get(self, request, *args, **kwargs):
        trainer = getattr(request.user, 'trainer', None)
        if not trainer:
            messages.error(request, "Access Denied: You are not registered as a Fitness Trainer.")
            return redirect('home')

        context = TrainerDashboardService.get_dashboard_metrics(trainer)
        return render(request, 'trainer_dashboard.html', context)


class TrainerMemberDetailView(View):
    def get(self, request, pk, *args, **kwargs):
        trainer = getattr(request.user, 'trainer', None)
        if not trainer:
            messages.error(request, "Access Denied: You are not registered as a Fitness Trainer.")
            return redirect('home')

        member = get_object_or_404(Member, pk=pk)
        

        membership = Membership.objects.filter(
        member=member,
        trainer=trainer,
        status=MembershipStatus.ACTIVE
        ).select_related('fitness_plan', 'batch').first()
        
        if not membership:
            messages.error(request, "Access Denied: This member is not assigned to your active programs.")
            return redirect('trainer-dashboard')

        # Member's attendance history
        attendances = Attendance.objects.filter(member=member, trainer=trainer).order_by('-attendance_date')
        total_att = attendances.count()
        present_late = attendances.filter(Q(status='Present') | Q(status='Late')).count()
        attendance_rate = int((present_late / total_att) * 100) if total_att > 0 else 100

        # Screening
        screenings = HealthScreening.objects.filter(member=member).select_related('slot')

        # Remarks
        remarks = TrainerRemark.objects.filter(member=member, trainer=trainer).order_by('-created_at')

        context = {
            'member': member,
            'membership': membership,
            'attendances': attendances,
            'attendance_rate': attendance_rate,
            'screenings': screenings,
            'remarks': remarks,
        }
        return render(request, 'trainer_member_detail.html', context)


class AddTrainerRemarkView(View):
    def post(self, request, pk, *args, **kwargs):
        trainer = getattr(request.user, 'trainer', None)
        if not trainer:
            messages.error(request, "Access Denied.")
            return redirect('home')

        member = get_object_or_404(Member, pk=pk)
        remark_text = request.POST.get('remark')
        if remark_text:
            TrainerRemark.objects.create(
                member=member,
                trainer=trainer,
                remark=remark_text
            )
            messages.success(request, f"Remark successfully added for {member.user.first_name or member.user.username}.")
        return redirect('trainer-member-detail', pk=pk)

