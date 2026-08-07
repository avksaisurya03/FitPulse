from django.contrib.auth.models import AbstractUser
from django.db import models
from core.choices.user_roles import UserRole

class User(AbstractUser):
    role = models.CharField(
        max_length=20,
        choices=UserRole.choices,
        default=UserRole.MEMBER
    )

    def is_admin(self):
        return self.role == UserRole.ADMIN or self.is_superuser

    def is_trainer(self):
        return self.role == UserRole.TRAINER

    def is_member_role(self):
        return self.role == UserRole.MEMBER

    def __str__(self):
        return f"{self.username} ({self.get_role_display()})"
