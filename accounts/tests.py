from django.test import TestCase
from django.contrib.auth import get_user_model
from core.choices.user_roles import UserRole

User = get_user_model()

class CustomUserModelTests(TestCase):
    def test_create_user_with_default_role(self):
        user = User.objects.create_user(username='testmember', password='password123')
        self.assertEqual(user.role, UserRole.MEMBER)
        self.assertTrue(user.is_member_role())
        self.assertFalse(user.is_admin())
        self.assertFalse(user.is_trainer())

    def test_create_trainer_user(self):
        user = User.objects.create_user(username='testtrainer', password='password123', role=UserRole.TRAINER)
        self.assertEqual(user.role, UserRole.TRAINER)
        self.assertTrue(user.is_trainer())
        self.assertFalse(user.is_admin())
