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
from accounts.views import StaffRequiredMixin
from members.models import Member, Membership, Attendance, HealthScreening, TrainerRemark
from batches.models import BatchSchedule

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
        context['active_memberships'] = trainer.memberships.filter(status='Active').select_related('member__user', 'batch', 'fitness_plan')
        context['plans'] = trainer.plans.all()
        return context

class TrainerCreateView(StaffRequiredMixin, SuccessMessageMixin, CreateView):
    model = FitnessTrainer
    template_name = "trainer_create.html"
    fields = ["trainer_name", "qualification", "experience", "specialization", "trainer_type", "profile_photo"]
    success_url = reverse_lazy("trainer-home")
    success_message = "Trainer '%(trainer_name)s' was created successfully."

class TrainerUpdateView(StaffRequiredMixin, SuccessMessageMixin, UpdateView):
    model = FitnessTrainer
    template_name = "trainer_update.html"
    fields = ["trainer_name", "qualification", "experience", "specialization", "trainer_type", "profile_photo"]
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


# --- Trainer Portal Views ---

@login_required
def trainer_dashboard_view(request):
    trainer = getattr(request.user, 'trainer', None)
    if not trainer:
        messages.error(request, "Access Denied: You are not registered as a Fitness Trainer.")
        return redirect('home')

    today = timezone.localdate()

    # Query statistics
    assigned_memberships = Membership.objects.filter(trainer=trainer, status='Active').select_related('member__user', 'batch', 'fitness_plan')
    assigned_members_count = assigned_memberships.count()
    
    todays_attendance = Attendance.objects.filter(trainer=trainer, attendance_date=today).select_related('member__user')
    todays_attendance_count = todays_attendance.filter(Q(status='Present') | Q(status='Late')).count()
    
    pending_screenings_count = HealthScreening.objects.filter(slot__trainer=trainer, status='Booked').count()
    
    # Active batches (Classes today)
    batches = BatchSchedule.objects.filter(trainer=trainer).select_related('fitness_plan')

    # Get Today's schedule timing
    current_time = timezone.localtime().time()
    todays_batches = []
    for b in batches:
        # timing is e.g. "06:00 AM - 07:30 AM"
        timing_str = b.timing.split('-')[0].strip()
        status = "Upcoming"
        try:
            batch_time = datetime.datetime.strptime(timing_str, "%I:%M %p").time()
            if batch_time.hour == current_time.hour:
                status = "Today's Batch"
            elif batch_time.hour < current_time.hour:
                status = "Completed Batch"
        except Exception:
            pass
        todays_batches.append({
            'batch': b,
            'status': status
        })

    # Sorting batches so active/upcoming comes first
    todays_batches.sort(key=lambda x: x['status'])

    context = {
        'trainer': trainer,
        'assigned_memberships': assigned_memberships,
        'assigned_members_count': assigned_members_count,
        'todays_attendance': todays_attendance,
        'todays_attendance_count': todays_attendance_count,
        'pending_screenings_count': pending_screenings_count,
        'todays_batches': todays_batches,
    }
    return render(request, 'trainer_dashboard.html', context)


@login_required
def trainer_member_detail_view(request, pk):
    trainer = getattr(request.user, 'trainer', None)
    if not trainer:
        messages.error(request, "Access Denied: You are not registered as a Fitness Trainer.")
        return redirect('home')

    member = get_object_or_404(Member, pk=pk)
    membership = Membership.objects.filter(member=member, trainer=trainer, status='Active').select_related('fitness_plan', 'batch').first()
    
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


@login_required
def add_trainer_remark_view(request, pk):
    trainer = getattr(request.user, 'trainer', None)
    if not trainer:
        messages.error(request, "Access Denied.")
        return redirect('home')

    member = get_object_or_404(Member, pk=pk)
    if request.method == 'POST':
        remark_text = request.POST.get('remark')
        if remark_text:
            TrainerRemark.objects.create(
                member=member,
                trainer=trainer,
                remark=remark_text
            )
            messages.success(request, f"Remark successfully added for {member.user.first_name or member.user.username}.")
    return redirect('trainer-member-detail', pk=pk)
