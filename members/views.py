import datetime
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.utils import timezone
from django.views import View
from django.contrib.auth.mixins import LoginRequiredMixin
from core.mixins import StaffRequiredMixin
from core.services import AdminDashboardService, MemberDashboardService
from members.services import MembershipService
from .models import Member, Membership
from .forms import EnrollmentForm
from plans.models import FitnessPlan
from batches.models import BatchSchedule

class DashboardRedirectView(LoginRequiredMixin, View):
    def get(self, request, *args, **kwargs):
        if request.user.is_staff:
            return redirect('admin-dashboard')
        elif hasattr(request.user, 'trainer') and request.user.trainer:
            return redirect('trainer-dashboard')
        else:
            return redirect('member-dashboard')


class MemberDashboardView(LoginRequiredMixin, View):
    def get(self, request, *args, **kwargs):
        if request.user.is_staff:
            return redirect('admin-dashboard')
            
        member, created = Member.objects.get_or_create(user=request.user)
        context = MemberDashboardService.get_dashboard_metrics(member)
        return render(request, 'member_dashboard.html', context)

    def post(self, request, *args, **kwargs):
        if request.user.is_staff:
            return redirect('admin-dashboard')
            
        member, created = Member.objects.get_or_create(user=request.user)
        
        if 'update_metrics' in request.POST:
            weight = request.POST.get('weight')
            height = request.POST.get('height')
            if weight and height:
                member.weight = weight
                member.height = height
                member.save()
                messages.success(request, "Bio metrics updated successfully!")
                return redirect('member-dashboard')

        context = MemberDashboardService.get_dashboard_metrics(member)
        return render(request, 'member_dashboard.html', context)


class PublicBatchesView(View):
    def get(self, request, *args, **kwargs):
        plan_id = request.GET.get('plan')
        
        if request.user.is_authenticated:
            member, created = Member.objects.get_or_create(user=request.user)
            active_memberships = Membership.objects.filter(member=member, status='ACTIVE')
            enrolled_batch_ids = list(active_memberships.values_list('batch_id', flat=True))
            enrolled_plan_ids = list(active_memberships.values_list('fitness_plan_id', flat=True))
        else:
            member = None
            enrolled_batch_ids = []
            enrolled_plan_ids = []
        
        batches = BatchSchedule.objects.select_related('fitness_plan', 'trainer')
        if plan_id:
            batches = batches.filter(fitness_plan_id=plan_id)
        available_batches = batches.all()

        context = {
            'member': member,
            'enrolled_batch_ids': enrolled_batch_ids,
            'enrolled_plan_ids': enrolled_plan_ids,
            'available_batches': available_batches,
        }
        return render(request, 'available_batches.html', context)


class EnrollPlanView(LoginRequiredMixin, View):
    def get(self, request, batch_id, *args, **kwargs):
        if request.user.is_staff:
            return redirect('admin-dashboard')

        member = get_object_or_404(Member, user=request.user)
        
        # Guard: check if already enrolled in an active membership
        from core.choices.membership import MembershipStatus
        from members.models import Membership
        if Membership.objects.filter(member=member, status=MembershipStatus.ACTIVE).exists():
            messages.warning(request, "You are already enrolled in an active fitness plan.")
            return redirect('member-dashboard')

        batch = get_object_or_404(BatchSchedule, id=batch_id)
        plan = batch.fitness_plan
        trainer = batch.trainer
        form = EnrollmentForm(member=member)

        context = {
            'batch': batch,
            'plan': plan,
            'trainer': trainer,
            'form': form
        }
        return render(request, 'enroll_plan.html', context)

    def post(self, request, batch_id, *args, **kwargs):
        if request.user.is_staff:
            return redirect('admin-dashboard')

        member = get_object_or_404(Member, user=request.user)
        batch = get_object_or_404(BatchSchedule, id=batch_id)
        plan = batch.fitness_plan
        trainer = batch.trainer
        form = EnrollmentForm(request.POST, request.FILES, member=member)

        if form.is_valid():
            payment_method = form.cleaned_data.get('payment_method')

            result = MembershipService.enroll_in_plan(
                member=member,
                batch=batch,
                payment_method=payment_method
            )

            if result['status'] == 'success':
                messages.success(request, result['message'])
            else:
                messages.error(request, result['message'])

            return redirect('member-dashboard')

        context = {
            'batch': batch,
            'plan': plan,
            'trainer': trainer,
            'form': form
        }
        return render(request, 'enroll_plan.html', context)


class AdminDashboardView(StaffRequiredMixin, View):
    def get(self, request, *args, **kwargs):
        context = AdminDashboardService.get_dashboard_metrics()
        return render(request, 'admin_dashboard.html', context)


class AdminReportsView(StaffRequiredMixin, View):
    def get(self, request, *args, **kwargs):
        from django.db.models import Sum, Count, Q
        from payments.models import Payment
        
        revenue_data = Payment.objects.paid().aggregate(total=Sum('amount'))
        total_revenue = revenue_data['total'] or 0

        plan_stats = FitnessPlan.objects.annotate(
            member_count=Count('memberships', filter=Q(memberships__status='ACTIVE'))
        ).values('plan_name', 'member_count', 'fee')

        plan_revenue = []
        for plan in plan_stats:
            pmt_sum = Payment.objects.filter(
                membership__fitness_plan__plan_name=plan['plan_name'],
                payment_status='Paid'
            ).aggregate(total=Sum('amount'))['total'] or 0
            plan_revenue.append({
                'plan_name': plan['plan_name'],
                'member_count': plan['member_count'],
                'total_fee_collected': pmt_sum
            })

        recent_payments = Payment.objects.select_related('member__user', 'membership__fitness_plan').order_by('-payment_date')[:10]

        context = {
            'total_revenue': total_revenue,
            'plan_revenue': plan_revenue,
            'recent_payments': recent_payments,
        }
        return render(request, 'admin_reports.html', context)


class AdminMembersView(StaffRequiredMixin, View):
    def get(self, request, *args, **kwargs):
        members = Member.objects.select_related('user').all().order_by('-join_date')
        return render(request, 'admin_members_list.html', {'members': members})


class AdminMemberDetailView(StaffRequiredMixin, View):
    def get(self, request, pk, *args, **kwargs):
        member = get_object_or_404(Member, pk=pk)
        memberships = Membership.objects.filter(member=member).order_by('-start_date')
        from payments.models import Payment
        payments = Payment.objects.filter(member=member).order_by('-payment_date')
        
        context = {
            'member': member,
            'memberships': memberships,
            'payments': payments
        }
        return render(request, 'admin_member_detail.html', context)


class AdminMemberDeleteView(StaffRequiredMixin, View):
    def get(self, request, pk, *args, **kwargs):
        member = get_object_or_404(Member, pk=pk)
        return render(request, 'admin_member_delete.html', {'member': member})

    def post(self, request, pk, *args, **kwargs):
        member = get_object_or_404(Member, pk=pk)
        user = member.user
        user.delete()  
        messages.success(request, f"Member '{user.first_name or user.username}' deleted successfully.")
        return redirect('admin-members')