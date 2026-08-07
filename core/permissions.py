from django.contrib.auth.mixins import UserPassesTestMixin
from core.choices.user_roles import UserRole

class TrainerRequiredMixin(UserPassesTestMixin):
    def test_func(self):
        return self.request.user.is_authenticated and (
            self.request.user.role == UserRole.TRAINER or self.request.user.is_staff
        )

class MemberRequiredMixin(UserPassesTestMixin):
    def test_func(self):
        return self.request.user.is_authenticated and (
            self.request.user.role == UserRole.MEMBER or self.request.user.is_staff
        )
