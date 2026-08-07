from django.db import models
from django.utils import timezone

class AttendanceQuerySet(models.QuerySet):
    def present(self):
        from core.choices.attendance import AttendanceStatus
        return self.filter(status=AttendanceStatus.PRESENT)

    def late(self):
        from core.choices.attendance import AttendanceStatus
        return self.filter(status=AttendanceStatus.LATE)

    def absent(self):
        from core.choices.attendance import AttendanceStatus
        return self.filter(status=AttendanceStatus.ABSENT)

    def present_or_late(self):
        from core.choices.attendance import AttendanceStatus
        return self.filter(status__in=[AttendanceStatus.PRESENT, AttendanceStatus.LATE])

    def today(self):
        return self.filter(attendance_date=timezone.localdate())

    def by_batch(self, batch):
        return self.filter(batch=batch)

    def by_trainer(self, trainer):
        return self.filter(trainer=trainer)

class AttendanceManager(models.Manager):
    def get_queryset(self):
        return AttendanceQuerySet(self.model, using=self._db)

    def present(self):
        return self.get_queryset().present()

    def late(self):
        return self.get_queryset().late()

    def absent(self):
        return self.get_queryset().absent()

    def present_or_late(self):
        return self.get_queryset().present_or_late()

    def today(self):
        return self.get_queryset().today()

    def by_batch(self, batch):
        return self.get_queryset().by_batch(batch)

    def by_trainer(self, trainer):
        return self.get_queryset().by_trainer(trainer)
