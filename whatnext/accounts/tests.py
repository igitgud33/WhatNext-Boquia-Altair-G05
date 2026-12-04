from django.test import TestCase

# Create your tests here.

from django.test import TestCase
from django.urls import reverse
from django.contrib.auth import get_user_model

User = get_user_model()


class AccountFeatureTests(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username="testuser",
            email="test@example.com",
            password="TestPass123!"
        )

        self.admin = User.objects.create_user(
            username="adminuser",
            email="admin@example.com",
            password="TestPass123!",
            role=User.Role.ADMIN
        )

    def test_signup_valid(self):
        """A user can register with valid information."""
        response = self.client.post(
            reverse("signup"),
            {
                "username": "newuser",
                "email": "new@example.com",
                "first_name": "New",
                "last_name": "User",
                "password1": "Strong-Test-Password-2026!",
                "password2": "Strong-Test-Password-2026!",
            }
        )

        self.assertEqual(response.status_code, 302)
        self.assertTrue(
            User.objects.filter(username="newuser").exists()
        )

    def test_signup_duplicate_email(self):
        """Registration rejects an email already in use."""
        response = self.client.post(
            reverse("signup"),
            {
                "username": "anotheruser",
                "email": "test@example.com",
                "first_name": "Another",
                "last_name": "User",
                "password1": "Strong-Test-Password-2026!",
                "password2": "Strong-Test-Password-2026!",
            }
        )

        self.assertEqual(response.status_code, 200)
        self.assertFalse(
            User.objects.filter(username="anotheruser").exists()
        )

    def test_signup_password_mismatch(self):
        """Registration rejects mismatched passwords."""
        response = self.client.post(
            reverse("signup"),
            {
                "username": "mismatchuser",
                "email": "mismatch@example.com",
                "first_name": "Mismatch",
                "last_name": "User",
                "password1": "Strong-Test-Password-2026!",
                "password2": "Different-Password-2026!",
            }
        )

        self.assertEqual(response.status_code, 200)
        self.assertFalse(
            User.objects.filter(username="mismatchuser").exists()
        )

    def test_profile_requires_login(self):
        """Unauthenticated users cannot access their profile."""
        response = self.client.get(reverse("profile"))

        self.assertEqual(response.status_code, 302)
        self.assertIn("login", response.url)

    def test_user_can_update_own_profile(self):
        """A logged-in user can update their own profile."""
        self.client.login(
            username="testuser",
            password="TestPass123!"
        )

        response = self.client.post(
            reverse("profile"),
            {
                "username": "updateduser",
                "email": "updated@example.com",
                "first_name": "Updated",
                "last_name": "Name",
            }
        )

        self.assertEqual(response.status_code, 302)

        self.user.refresh_from_db()
        self.assertEqual(self.user.username, "updateduser")
        self.assertEqual(self.user.email, "updated@example.com")

    def test_admin_dashboard_requires_login(self):
        """Unauthenticated users cannot access the admin dashboard."""
        response = self.client.get(reverse("admin_dashboard"))

        self.assertEqual(response.status_code, 302)
        self.assertIn("login", response.url)

    def test_regular_user_cannot_access_admin_dashboard(self):
        """Regular users cannot access the admin dashboard."""
        self.client.login(
            username="testuser",
            password="TestPass123!"
        )

        response = self.client.get(reverse("admin_dashboard"))

        self.assertEqual(response.status_code, 302)

    def test_admin_can_access_admin_dashboard(self):
        """Administrators can access the admin dashboard."""
        self.client.login(
            username="adminuser",
            password="TestPass123!"
        )

        response = self.client.get(reverse("admin_dashboard"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "admin")
