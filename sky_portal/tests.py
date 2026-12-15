# Naglis Bumbulis (GitHub: nbCode-CS)
from django.contrib.auth import get_user
from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse


class LoginTests(TestCase):
    def setUp(self):
        self.password = 'Str0ng-pass-123'
        self.user = User.objects.create_user('alice', password=self.password)

    def test_login_page_is_public(self):
        response = self.client.get(reverse('login'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'login.html')

    def test_valid_credentials_log_in_and_redirect_home(self):
        response = self.client.post(reverse('login'), {
            'username': 'alice',
            'password': self.password,
        })
        self.assertRedirects(response, '/')
        self.assertTrue(get_user(self.client).is_authenticated)

    def test_wrong_password_shows_error(self):
        response = self.client.post(reverse('login'), {
            'username': 'alice',
            'password': 'wrong-password',
        })
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Invalid username or password')
        self.assertFalse(get_user(self.client).is_authenticated)

    def test_protected_page_redirects_anonymous_user_to_login(self):
        response = self.client.get('/')
        self.assertRedirects(response, '/login/?next=/')


class LogoutTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user('alice', password='Str0ng-pass-123')
        self.client.force_login(self.user)

    def test_logout_ends_session_and_redirects_to_login(self):
        response = self.client.post(reverse('logout'))
        self.assertRedirects(response, reverse('login'))
        self.assertFalse(get_user(self.client).is_authenticated)

    def test_logout_requires_post(self):
        response = self.client.get(reverse('logout'))
        self.assertEqual(response.status_code, 405)
        self.assertTrue(get_user(self.client).is_authenticated)


class RegistrationTests(TestCase):
    def test_register_page_is_public(self):
        response = self.client.get(reverse('register'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'register.html')

    def test_valid_registration_creates_user_and_signs_in(self):
        response = self.client.post(reverse('register'), {
            'username': 'newuser',
            'password1': 'Str0ng-pass-789',
            'password2': 'Str0ng-pass-789',
        })
        self.assertRedirects(response, '/')
        self.assertTrue(User.objects.filter(username='newuser').exists())
        user = get_user(self.client)
        self.assertTrue(user.is_authenticated)
        self.assertEqual(user.username, 'newuser')

    def test_mismatched_passwords_are_rejected(self):
        response = self.client.post(reverse('register'), {
            'username': 'newuser',
            'password1': 'Str0ng-pass-789',
            'password2': 'Different-pass-789',
        })
        self.assertEqual(response.status_code, 200)
        self.assertFalse(User.objects.filter(username='newuser').exists())
        self.assertTrue(response.context['form'].errors)

    def test_weak_password_is_rejected(self):
        self.client.post(reverse('register'), {
            'username': 'newuser',
            'password1': '12345',
            'password2': '12345',
        })
        self.assertFalse(User.objects.filter(username='newuser').exists())

    def test_duplicate_username_is_rejected(self):
        User.objects.create_user('taken', password='Str0ng-pass-123')
        self.client.post(reverse('register'), {
            'username': 'taken',
            'password1': 'Str0ng-pass-789',
            'password2': 'Str0ng-pass-789',
        })
        self.assertEqual(User.objects.filter(username='taken').count(), 1)
