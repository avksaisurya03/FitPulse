from django.shortcuts import get_object_or_404
from core.choices.membership import MembershipStatus
from core.choices.screening import ScreeningStatus
from screenings.models import HealthScreening
from members.models import Membership
from payments.services import PaymentService

class MembershipService:
    @staticmethod
    def enroll_in_plan(member, batch, payment_method, health_certificate_file=None):
        plan = batch.fitness_plan
        trainer = batch.trainer

        # 1. Enforce Health Screening check
        screening = HealthScreening.objects.filter(member=member, status=ScreeningStatus.COMPLETED).first()
        if not screening:
            return {'status': 'error', 'message': "You must complete your health screening before enrolling in a fitness plan."}

        # 2. Check duplicate enrollment (one active plan allowed at a time)
        if Membership.objects.filter(member=member, status=MembershipStatus.ACTIVE).exists():
            return {'status': 'error', 'message': "You are already enrolled in an active fitness plan."}

        # 3. Save health certificate if provided
        if health_certificate_file:
            member.health_certificate = health_certificate_file
            member.save()

        # 4. Create active Membership
        membership = Membership.objects.create(
            member=member,
            fitness_plan=plan,
            batch=batch,
            trainer=trainer,
            fee=plan.fee,
            duration_months=plan.calculated_months,
            status=MembershipStatus.ACTIVE
        )

        # 5. Create Payment record
        PaymentService.log_payment(
            member=member,
            membership=membership,
            amount=plan.fee,
            payment_method=payment_method
        )

        return {
            'status': 'success', 
            'membership': membership, 
            'message': f"Successfully enrolled in '{plan.plan_name}' (Batch: {batch.batch_name})!"
        }
