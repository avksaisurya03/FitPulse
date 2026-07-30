import datetime
import json
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.admin.views.decorators import staff_member_required
from django.db.models import Sum, Count, Q
from django.http import JsonResponse
from django.utils import timezone
from django.views.decorators.csrf import csrf_exempt

from .models import Member, Membership, Payment, ScreeningSlot, HealthScreening, Attendance, TrainerRemark
from .forms import EnrollmentForm
from plans.models import FitnessPlan
from trainers.models import FitnessTrainer
from batches.models import BatchSchedule

@login_required
def dashboard_redirect_view(request):
    if request.user.is_staff:
        return redirect('admin-dashboard')
    elif hasattr(request.user, 'trainer') and request.user.trainer:
        return redirect('trainer-dashboard')
    else:
        return redirect('member-dashboard')

@login_required
def member_dashboard_view(request):
    if request.user.is_staff:
        return redirect('admin-dashboard')
        
    member, created = Member.objects.get_or_create(user=request.user)
    
    if request.method == 'POST' and 'update_metrics' in request.POST:
        weight = request.POST.get('weight')
        height = request.POST.get('height')
        if weight and height:
            member.weight = weight
            member.height = height
            member.save()
            messages.success(request, "Bio metrics updated successfully!")
            return redirect('member-dashboard')
    active_membership = Membership.objects.filter(member=member, status='Active').select_related('fitness_plan', 'batch', 'trainer').first()
    payments = Payment.objects.filter(member=member).order_by('-payment_date')
    
    # Calculate Attendance Rate
    attendances = Attendance.objects.filter(member=member)
    total_att = attendances.count()
    present_late = attendances.filter(Q(status='Present') | Q(status='Late')).count()
    attendance_rate = int((present_late / total_att) * 100) if total_att > 0 else 100
    
    # Health Screening status
    screening = HealthScreening.objects.filter(member=member).select_related('slot').order_by('-id').first()
    
    # Remarks
    remarks = TrainerRemark.objects.filter(member=member).select_related('trainer').order_by('-created_at')
    
    # Notifications / Alerts
    notifications = []
    if active_membership:
        days = active_membership.days_remaining
        if days <= 5:
            notifications.append(f"⚠ Membership expires in {days} days. Renew now.")
            
    if screening:
        if screening.status == 'Booked':
            notifications.append(f"📅 Health Screening booked for {screening.slot.date} at {screening.slot.time.strftime('%I:%M %p')}.")
        elif screening.status == 'Approved':
            notifications.append(f"✅ Health Screening approved by trainer/admin.")
            
    if remarks.exists():
        notifications.append(f"🔔 Trainer added a new remark: \"{remarks.first().remark}\"")

    context = {
        'member': member,
        'active_membership': active_membership,
        'payments': payments,
        'attendance_rate': attendance_rate,
        'present_count': attendances.filter(status='Present').count(),
        'late_count': attendances.filter(status='Late').count(),
        'absent_count': attendances.filter(status='Absent').count(),
        'screening': screening,
        'remarks': remarks,
        'notifications': notifications,
    }
    return render(request, 'member_dashboard.html', context)

@login_required
def book_screening_view(request):
    if request.user.is_staff:
        return redirect('admin-dashboard')
        
    member, created = Member.objects.get_or_create(user=request.user)
    
    # Check if member already has a booked/pending/approved screening
    existing_screening = HealthScreening.objects.filter(member=member).exclude(status='Rejected').first()
    if existing_screening:
        messages.warning(request, f"You already have a health screening booking status: {existing_screening.status}.")
        return redirect('member-dashboard')
        
    if request.method == 'POST':
        slot_id = request.POST.get('slot_id')
        if slot_id:
            slot = get_object_or_404(ScreeningSlot, id=slot_id, is_booked=False)
            HealthScreening.objects.create(
                member=member,
                slot=slot,
                status='Booked'
            )
            slot.is_booked = True
            slot.save()
            messages.success(request, f"Successfully booked Health Screening on {slot.date} at {slot.time.strftime('%I:%M %p')}!")
            return redirect('member-dashboard')
            
    # Show available future slots
    available_slots = ScreeningSlot.objects.filter(
        date__gte=datetime.date.today(),
        is_booked=False
    ).select_related('trainer').order_by('date', 'time')
    
    return render(request, 'book_screening.html', {'available_slots': available_slots})

def public_batches_view(request):
    plan_id = request.GET.get('plan')
    
    if request.user.is_authenticated:
        member, created = Member.objects.get_or_create(user=request.user)
        active_memberships = Membership.objects.filter(member=member, status='Active')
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

@login_required
def enroll_plan_view(request, batch_id):
    if request.user.is_staff:
        return redirect('admin-dashboard')

    member = get_object_or_404(Member, user=request.user)
    batch = get_object_or_404(BatchSchedule, id=batch_id)
    plan = batch.fitness_plan
    trainer = batch.trainer

    # Enforce Health Screening check
    screening = HealthScreening.objects.filter(member=member, status='Completed').first()
    if not screening:
        # fallback check for Approved
        screening = HealthScreening.objects.filter(member=member, status='Approved').first()
        if not screening:
            messages.error(request, "You must complete your health screening before enrolling in a fitness plan.")
            return redirect('member-dashboard')

    if Membership.objects.filter(member=member, fitness_plan=plan, status='Active').exists():
        messages.warning(request, f"You are already enrolled in the '{plan.plan_name}' plan.")
        return redirect('member-dashboard')

    if request.method == 'POST':
        form = EnrollmentForm(request.POST, request.FILES, member=member)
        if form.is_valid():
            health_cert = form.cleaned_data.get('health_certificate')
            if health_cert:
                member.health_certificate = health_cert
                member.save()

            payment_method = form.cleaned_data.get('payment_method')

            membership = Membership.objects.create(
                member=member,
                fitness_plan=plan,
                batch=batch,
                trainer=trainer,
                fee=plan.fee,
                duration_months=plan.calculated_months,
                status='Active'
            )

            Payment.objects.create(
                member=member,
                membership=membership,
                amount=plan.fee,
                payment_method=payment_method,
                payment_status='Paid'
            )

            messages.success(request, f"Successfully enrolled in '{plan.plan_name}' (Batch: {batch.batch_name})!")
            return redirect('member-dashboard')
    else:
        form = EnrollmentForm(member=member)

    context = {
        'batch': batch,
        'plan': plan,
        'trainer': trainer,
        'form': form
    }
    return render(request, 'enroll_plan.html', context)

@staff_member_required
def admin_dashboard_view(request):
    total_members = Member.objects.count()
    total_trainers = FitnessTrainer.objects.count()
    total_plans = FitnessPlan.objects.count()
    
    revenue_data = Payment.objects.filter(payment_status='Paid').aggregate(total=Sum('amount'))
    total_revenue = revenue_data['total'] or 0

    # Advanced Admin Stats
    today = timezone.localdate()
    todays_joining = Member.objects.filter(join_date=today).count()
    pending_screenings = HealthScreening.objects.filter(status='Booked').count()
    active_members = Membership.objects.filter(status='Active').count()
    
    # Expiring memberships in <= 7 days
    expiring_count = 0
    for mship in Membership.objects.filter(status='Active'):
        if mship.days_remaining <= 7:
            expiring_count += 1
            
    # Overall attendance rate across gym
    all_atts = Attendance.objects.all()
    total_atts = all_atts.count()
    present_late_atts = all_atts.filter(Q(status='Present') | Q(status='Late')).count()
    overall_attendance_rate = int((present_late_atts / total_atts) * 100) if total_atts > 0 else 100

    # Screenings list
    screenings = HealthScreening.objects.select_related('member__user', 'slot__trainer').filter(status='Booked').order_by('slot__date')

    context = {
        'total_members': total_members,
        'total_trainers': total_trainers,
        'total_plans': total_plans,
        'total_revenue': total_revenue,
        'todays_joining': todays_joining,
        'pending_screenings_count': pending_screenings,
        'active_members_count': active_members,
        'expiring_count': expiring_count,
        'overall_attendance_rate': overall_attendance_rate,
        'screenings': screenings,
    }
    return render(request, 'admin_dashboard.html', context)

@staff_member_required
def admin_approve_screening_view(request, pk):
    screening = get_object_or_404(HealthScreening, id=pk)
    screening.status = 'Approved'
    screening.save()
    messages.success(request, f"Health screening for {screening.member} approved.")
    return redirect('admin-dashboard')

@staff_member_required
def admin_complete_screening_view(request, pk):
    screening = get_object_or_404(HealthScreening, id=pk)
    screening.status = 'Completed'
    screening.save()
    messages.success(request, f"Health screening for {screening.member} completed.")
    return redirect('admin-dashboard')

@staff_member_required
def admin_reports_view(request):
    revenue_data = Payment.objects.filter(payment_status='Paid').aggregate(total=Sum('amount'))
    total_revenue = revenue_data['total'] or 0

    plan_stats = FitnessPlan.objects.annotate(
        member_count=Count('memberships', filter=Q(memberships__status='Active'))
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

@staff_member_required
def admin_members_view(request):
    members = Member.objects.select_related('user').all().order_by('-join_date')
    return render(request, 'admin_members_list.html', {'members': members})

@staff_member_required
def admin_member_detail_view(request, pk):
    member = get_object_or_404(Member, pk=pk)
    memberships = Membership.objects.filter(member=member).order_by('-start_date')
    payments = Payment.objects.filter(member=member).order_by('-payment_date')
    
    context = {
        'member': member,
        'memberships': memberships,
        'payments': payments
    }
    return render(request, 'admin_member_detail.html', context)

@staff_member_required
def admin_member_delete_view(request, pk):
    member = get_object_or_404(Member, pk=pk)
    user = member.user
    if request.method == 'POST':
        user.delete()  
        messages.success(request, f"Member '{user.first_name or user.username}' deleted successfully.")
        return redirect('admin-members')
    return render(request, 'admin_member_delete.html', {'member': member})

@csrf_exempt
def mark_qr_attendance_api(request):
    if request.method != 'POST':
        return JsonResponse({'status': 'error', 'message': 'Only POST requests allowed.'}, status=400)

    try:
        data = json.loads(request.body)
    except json.JSONDecodeError:
        return JsonResponse({'status': 'error', 'message': 'Invalid JSON.'}, status=400)

    qr_token = data.get('qr_token')
    trainer_user_id = data.get('trainer_user_id')

    if not qr_token or not trainer_user_id:
        return JsonResponse({'status': 'error', 'message': 'Missing fields.'}, status=400)

    # Resolve Trainer
    trainer_user = get_object_or_404(User, id=trainer_user_id)
    trainer = getattr(trainer_user, 'trainer', None)
    if not trainer:
        return JsonResponse({'status': 'error', 'message': 'Scan Denied: Logged-in user is not a Fitness Trainer.'}, status=403)

    # Resolve Member
    member = Member.objects.filter(qr_token=qr_token).select_related('user').first()
    if not member:
        return JsonResponse({'status': 'error', 'message': 'Access Denied: Invalid QR code.'}, status=404)

    # Resolve active membership & Verify active status
    membership = Membership.objects.filter(member=member).select_related('batch', 'trainer', 'fitness_plan').first()
    if not membership:
        return JsonResponse({'status': 'error', 'message': 'Access Denied: No membership enrollment found.'}, status=403)

    if membership.status == 'Frozen':
        return JsonResponse({'status': 'error', 'message': 'Access Denied: Membership is Frozen.'}, status=403)
    elif membership.status == 'Expired':
        return JsonResponse({'status': 'error', 'message': 'Access Denied: Membership is Expired.'}, status=403)
    elif membership.status == 'Cancelled':
        return JsonResponse({'status': 'error', 'message': 'Access Denied: Membership is Cancelled.'}, status=403)
    elif membership.status != 'Active':
        return JsonResponse({'status': 'error', 'message': f'Access Denied: Status is {membership.status}.'}, status=403)

    # Verify Trainer assignment
    if membership.trainer != trainer:
        return JsonResponse({'status': 'error', 'message': f'Access Denied: Not assigned to Trainer {trainer.trainer_name}.'}, status=403)

    # Verify Batch assignment
    batch = membership.batch
    if not batch:
        return JsonResponse({'status': 'error', 'message': 'Access Denied: No batch assigned.'}, status=403)

    # Prevent double-logging today
    today = timezone.localdate()
    existing_attendance = Attendance.objects.filter(member=member, attendance_date=today).first()
    if existing_attendance:
        return JsonResponse({
            'status': 'warning',
            'message': f'Attendance Already Marked for today as {existing_attendance.status}.',
            'member_name': f"{member.user.first_name or member.user.username}",
            'workout': batch.fitness_plan.plan_name,
            'trainer': trainer.trainer_name
        })

    # Auto check-in Late Status Calculation
    now_time = timezone.localtime().time()
    attendance_status = "Present"
    try:
        timing_str = batch.timing.split('-')[0].strip()
        batch_start_dt = datetime.datetime.strptime(timing_str, "%I:%M %p")
        batch_start_time = batch_start_dt.time()
        
        today_dummy = datetime.date.today()
        dt_start = datetime.datetime.combine(today_dummy, batch_start_time)
        dt_now = datetime.datetime.combine(today_dummy, now_time)
        diff_minutes = (dt_now - dt_start).total_seconds() / 60
        
        if diff_minutes > 15:
            attendance_status = "Late"
    except Exception:
        pass

    # Record Attendance
    Attendance.objects.create(
        member=member,
        trainer=trainer,
        batch=batch,
        status=attendance_status
    )

    member_name = member.user.first_name or member.user.username
    greeting = f"Good Morning {member_name}!" if now_time.hour < 12 else f"Good Afternoon {member_name}!"
    
    return JsonResponse({
        'status': 'success',
        'message': f'{greeting} Attendance Marked successfully.',
        'check_in_status': attendance_status,
        'member_name': member_name,
        'workout': batch.fitness_plan.plan_name,
        'trainer': trainer.trainer_name
    })