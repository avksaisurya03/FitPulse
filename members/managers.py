from django.db import models
import datetime
from core.models import SoftDeleteQuerySet, SoftDeleteManager

class MembershipQuerySet(SoftDeleteQuerySet):
    def active(self):
        from core.choices.membership import MembershipStatus
        return self.filter(status=MembershipStatus.ACTIVE)

    def expired(self):
        from core.choices.membership import MembershipStatus
        return self.filter(status=MembershipStatus.EXPIRED)

    def cancelled(self):
        from core.choices.membership import MembershipStatus
        return self.filter(status=MembershipStatus.CANCELLED)

    def frozen(self):
        from core.choices.membership import MembershipStatus
        return self.filter(status=MembershipStatus.FROZEN)

    def pending(self):
        from core.choices.membership import MembershipStatus
        return self.filter(status=MembershipStatus.PENDING)

class MembershipManager(SoftDeleteManager):
    def get_queryset(self):
        return MembershipQuerySet(self.model, using=self._db).alive()

    def active(self):
        return self.get_queryset().active()

    def expired(self):
        return self.get_queryset().expired()

    def cancelled(self):
        return self.get_queryset().cancelled()

    def frozen(self):
        return self.get_queryset().frozen()

    def pending(self):
        return self.get_queryset().pending()
