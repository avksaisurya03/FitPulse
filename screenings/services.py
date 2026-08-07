from django.shortcuts import get_object_or_404
from core.choices.screening import ScreeningStatus
from screenings.models import ScreeningSlot, HealthScreening

class ScreeningService:
    @staticmethod
    def book_screening(member, slot_id, form_data):
        # Check if member already has a booked/pending/approved screening
        existing_screening = HealthScreening.objects.filter(member=member).exclude(status=ScreeningStatus.REJECTED).first()
        if existing_screening:
            return {'status': 'error', 'message': f"You already have a health screening booking status: {existing_screening.status}."}
            
        slot = get_object_or_404(ScreeningSlot, id=slot_id, is_booked=False)
        screening = HealthScreening.objects.create(
            member=member,
            slot=slot,
            status=ScreeningStatus.PENDING,
            height=form_data['height'],
            weight=form_data['weight'],
            goal=form_data['goal'],
            has_diabetes=form_data['has_diabetes'],
            diabetes_details=form_data.get('diabetes_details', ''),
            has_asthma=form_data['has_asthma'],
            asthma_details=form_data.get('asthma_details', ''),
            has_heart_disease=form_data['has_heart_disease'],
            heart_disease_details=form_data.get('heart_disease_details', ''),
            has_previous_surgery=form_data['has_previous_surgery'],
            surgery_details=form_data.get('surgery_details', ''),
            has_allergies=form_data['has_allergies'],
            allergy_details=form_data.get('allergy_details', ''),
            certificate=form_data['certificate']
        )
        slot.is_booked = True
        slot.save()
        return {
            'status': 'success', 
            'screening': screening, 
            'message': f"Successfully booked Health Screening on {slot.date} at {slot.time.strftime('%I:%M %p')}!"
        }

    @staticmethod
    def approve_screening(screening_id):
        screening = get_object_or_404(HealthScreening, id=screening_id)
        screening.status = ScreeningStatus.APPROVED
        screening.save()
        return screening

    @staticmethod
    def start_screening(screening_id):
        screening = get_object_or_404(HealthScreening, id=screening_id)
        screening.status = ScreeningStatus.IN_PROGRESS
        screening.save()
        return screening

    @staticmethod
    def complete_screening(screening_id, notes, height=None, weight=None, goal=None):
        screening = get_object_or_404(HealthScreening, id=screening_id)
        screening.status = ScreeningStatus.COMPLETED
        screening.trainer_notes = notes
        if height is not None:
            screening.height = height
        if weight is not None:
            screening.weight = weight
        if goal is not None:
            screening.goal = goal
        screening.save()
        return screening

    @staticmethod
    def reject_screening(screening_id):
        screening = get_object_or_404(HealthScreening, id=screening_id)
        screening.status = ScreeningStatus.REJECTED
        screening.save()
        
        # Free up the slot
        slot = screening.slot
        slot.is_booked = False
        slot.save()
        return screening

    @staticmethod
    def reschedule_screening(screening_id):
        screening = get_object_or_404(HealthScreening, id=screening_id)
        screening.status = ScreeningStatus.RESCHEDULED
        screening.save()
        
        # Free up the slot
        slot = screening.slot
        slot.is_booked = False
        slot.save()
        return screening
