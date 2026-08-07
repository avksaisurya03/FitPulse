from core.choices.payment import PaymentStatus, PaymentMethod
from payments.models import Payment

class PaymentService:
    @staticmethod
    def log_payment(member, membership, amount, payment_method=PaymentMethod.UPI, payment_status=PaymentStatus.PAID):
        payment = Payment.objects.create(
            member=member,
            membership=membership,
            amount=amount,
            payment_method=payment_method,
            payment_status=payment_status
        )
        return payment
