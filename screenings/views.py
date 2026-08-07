import datetime
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.views import View
from django.contrib.auth.mixins import LoginRequiredMixin
from core.mixins import StaffRequiredMixin
from members.models import Member
from screenings.models import ScreeningSlot, HealthScreening
from screenings.services import ScreeningService

from screenings.forms import HealthScreeningForm

class BookScreeningView(LoginRequiredMixin, View):
    template_name = 'book_screening.html'

    def get(self, request, *args, **kwargs):
        if request.user.is_staff:
            return redirect('admin-dashboard')
            
        member, created = Member.objects.get_or_create(user=request.user)
        slot_id = request.GET.get('slot_id')
        
        if slot_id:
            slot = get_object_or_404(ScreeningSlot, id=slot_id)
            if slot.is_booked:
                messages.warning(request, "This screening slot is already booked. Please choose another one.")
                return redirect('book-screening')
            form = HealthScreeningForm()
            return render(request, 'fill_questionnaire.html', {'slot': slot, 'form': form})
            
        available_slots = ScreeningSlot.objects.filter(
            date__gte=datetime.date.today(),
            is_booked=False
        ).select_related('trainer').order_by('date', 'time')
        
        return render(request, self.template_name, {'available_slots': available_slots})

    def post(self, request, *args, **kwargs):
        if request.user.is_staff:
            return redirect('admin-dashboard')
            
        member, created = Member.objects.get_or_create(user=request.user)
        slot_id = request.GET.get('slot_id')
        
        if slot_id:
            slot = get_object_or_404(ScreeningSlot, id=slot_id)
            if slot.is_booked:
                messages.warning(request, "This screening slot is already booked. Please choose another one.")
                return redirect('book-screening')
                
            form = HealthScreeningForm(request.POST, request.FILES)
            if form.is_valid():
                result = ScreeningService.book_screening(member, slot_id, form.cleaned_data)
                if result['status'] == 'success':
                    messages.success(request, result['message'])
                    return redirect('member-dashboard')
                else:
                    messages.warning(request, result['message'])
                    return redirect('book-screening')
            else:
                return render(request, 'fill_questionnaire.html', {'slot': slot, 'form': form})
                
        # If POST from slot selection list
        slot_id_from_post = request.POST.get('slot_id')
        if slot_id_from_post:
            return redirect(f"/screenings/book/?slot_id={slot_id_from_post}")
            
        return redirect('book-screening')


from core.permissions import TrainerRequiredMixin

class ApproveScreeningView(TrainerRequiredMixin, View):
    def get(self, request, pk, *args, **kwargs):
        ScreeningService.approve_screening(pk)
        messages.success(request, "Health screening approved.")
        if request.user.is_staff:
            return redirect('admin-dashboard')
        return redirect('trainer-dashboard')


class StartScreeningView(TrainerRequiredMixin, View):
    def get(self, request, pk, *args, **kwargs):
        ScreeningService.start_screening(pk)
        messages.success(request, "Health screening marked In Progress.")
        if request.user.is_staff:
            return redirect('admin-dashboard')
        return redirect('trainer-dashboard')


class CompleteScreeningView(TrainerRequiredMixin, View):
    def get(self, request, pk, *args, **kwargs):
        notes = request.GET.get('notes', 'Completed successfully.')
        ScreeningService.complete_screening(pk, notes)
        messages.success(request, "Health screening completed.")
        if request.user.is_staff:
            return redirect('admin-dashboard')
        return redirect('trainer-dashboard')

    def post(self, request, pk, *args, **kwargs):
        notes = request.POST.get('trainer_notes') or request.POST.get('notes') or 'Completed successfully.'
        height_raw = request.POST.get('height')
        weight_raw = request.POST.get('weight')
        goal = request.POST.get('goal')

        try:
            height = float(height_raw) if height_raw else None
        except (ValueError, TypeError):
            height = None

        try:
            weight = float(weight_raw) if weight_raw else None
        except (ValueError, TypeError):
            weight = None

        ScreeningService.complete_screening(pk, notes, height=height, weight=weight, goal=goal)
        messages.success(request, "Health screening completed.")
        if request.user.is_staff:
            return redirect('admin-dashboard')
        return redirect('trainer-dashboard')


class RejectScreeningView(TrainerRequiredMixin, View):
    def get(self, request, pk, *args, **kwargs):
        ScreeningService.reject_screening(pk)
        messages.success(request, "Health screening rejected.")
        if request.user.is_staff:
            return redirect('admin-dashboard')
        return redirect('trainer-dashboard')


class RescheduleScreeningView(TrainerRequiredMixin, View):
    def get(self, request, pk, *args, **kwargs):
        ScreeningService.reschedule_screening(pk)
        messages.success(request, "Health screening rescheduled.")
        if request.user.is_staff:
            return redirect('admin-dashboard')
        return redirect('trainer-dashboard')


class AdminScreeningListView(StaffRequiredMixin, View):
    template_name = 'admin_screenings.html'

    def get(self, request, *args, **kwargs):
        status_filter = request.GET.get('status')
        screenings = HealthScreening.objects.select_related('member__user', 'slot__trainer').all().order_by('-id')
        
        if status_filter and status_filter != 'ALL':
            screenings = screenings.filter(status=status_filter)
            
        from core.choices.screening import ScreeningStatus
        context = {
            'screenings': screenings,
            'selected_status': status_filter or 'ALL',
            'statuses': ScreeningStatus.choices,
        }
        return render(request, self.template_name, context)


from screenings.forms import ScreeningSlotForm

class TrainerManageSlotsView(TrainerRequiredMixin, View):
    template_name = 'trainer_slots.html'

    def get(self, request, *args, **kwargs):
        trainer = request.user.trainer
        slots = ScreeningSlot.objects.filter(trainer=trainer).order_by('date', 'time')
        form = ScreeningSlotForm()
        return render(request, self.template_name, {
            'slots': slots,
            'form': form
        })

    def post(self, request, *args, **kwargs):
        trainer = request.user.trainer
        form = ScreeningSlotForm(request.POST)
        if form.is_valid():
            slot = form.save(commit=False)
            slot.trainer = trainer
            slot.save()
            messages.success(request, f"New availability slot created for {slot.date} at {slot.time.strftime('%I:%M %p')}.")
            return redirect('trainer-slots')
        
        slots = ScreeningSlot.objects.filter(trainer=trainer).order_by('date', 'time')
        return render(request, self.template_name, {
            'slots': slots,
            'form': form
        })


class TrainerDeleteSlotView(TrainerRequiredMixin, View):
    def post(self, request, pk, *args, **kwargs):
        trainer = request.user.trainer
        slot = get_object_or_404(ScreeningSlot, pk=pk, trainer=trainer)
        if slot.is_booked:
            messages.error(request, "Cannot delete a slot that has already been booked by a member.")
        else:
            slot.delete()
            messages.success(request, "Availability slot deleted successfully.")
        return redirect('trainer-slots')

