from django.db import models
from core.choices.payment import PaymentStatus, PaymentMethod
from core.models import SoftDeleteModel
from .managers import PaymentManager

class Payment(SoftDeleteModel):
    member = models.ForeignKey(
        'members.Member', 
        on_delete=models.CASCADE, 
        related_name='payments'
    )
    membership = models.ForeignKey(
        'members.Membership', 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True, 
        related_name='payments'
    )
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    payment_date = models.DateTimeField(auto_now_add=True)
    payment_method = models.CharField(
        max_length=50, 
        choices=PaymentMethod.choices, 
        default=PaymentMethod.UPI
    )  
    payment_status = models.CharField(
        max_length=20, 
        choices=PaymentStatus.choices, 
        default=PaymentStatus.PAID
    )

    objects = PaymentManager()

    def __str__(self):
        return f"{self.member} - ₹{self.amount} - {self.get_payment_status_display()} ({self.get_payment_method_display()})"
