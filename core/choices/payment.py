from django.db import models

class PaymentStatus(models.TextChoices):
    PAID = 'PAID', 'Paid'
    PENDING = 'PENDING', 'Pending'
    FAILED = 'FAILED', 'Failed'

class PaymentMethod(models.TextChoices):
    UPI = 'UPI', 'UPI'
    CARD = 'CARD', 'Card'
    NET_BANKING = 'NET_BANKING', 'Net Banking'
    CASH = 'CASH', 'Cash'
