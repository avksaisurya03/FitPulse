from django.db import models

class ScreeningQuerySet(models.QuerySet):
    def pending(self):
        from core.choices.screening import ScreeningStatus
        return self.filter(status=ScreeningStatus.PENDING)

    def approved(self):
        from core.choices.screening import ScreeningStatus
        return self.filter(status=ScreeningStatus.APPROVED)

    def in_progress(self):
        from core.choices.screening import ScreeningStatus
        return self.filter(status=ScreeningStatus.IN_PROGRESS)

    def completed(self):
        from core.choices.screening import ScreeningStatus
        return self.filter(status=ScreeningStatus.COMPLETED)

    def rejected(self):
        from core.choices.screening import ScreeningStatus
        return self.filter(status=ScreeningStatus.REJECTED)

    def for_member(self, member):
        return self.filter(member=member)

    def for_trainer(self, trainer):
        return self.filter(slot__trainer=trainer)

class ScreeningManager(models.Manager):
    def get_queryset(self):
        return ScreeningQuerySet(self.model, using=self._db)

    def pending(self):
        return self.get_queryset().pending()

    def approved(self):
        return self.get_queryset().approved()

    def in_progress(self):
        return self.get_queryset().in_progress()

    def completed(self):
        return self.get_queryset().completed()

    def rejected(self):
        return self.get_queryset().rejected()

    def for_member(self, member):
        return self.get_queryset().for_member(member)

    def for_trainer(self, trainer):
        return self.get_queryset().for_trainer(trainer)
