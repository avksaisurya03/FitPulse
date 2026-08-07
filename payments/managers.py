from django.db import models
from core.models import SoftDeleteQuerySet, SoftDeleteManager

class PaymentQuerySet(SoftDeleteQuerySet):
    def paid(self):
        from core.choices.payment import PaymentStatus
        return self.filter(payment_status=PaymentStatus.PAID)

    def pending(self):
        from core.choices.payment import PaymentStatus
        return self.filter(payment_status=PaymentStatus.PENDING)

    def failed(self):
        from core.choices.payment import PaymentStatus
        return self.filter(payment_status=PaymentStatus.FAILED)

    def total_revenue(self):
        return self.paid().aggregate(total=models.Sum('amount'))['total'] or 0

class PaymentManager(SoftDeleteManager):
    def get_queryset(self):
        return PaymentQuerySet(self.model, using=self._db).alive()

    def paid(self):
        return self.get_queryset().paid()

    def pending(self):
        return self.get_queryset().pending()

    def failed(self):
        return self.get_queryset().failed()

    def total_revenue(self):
        return self.get_queryset().total_revenue()
