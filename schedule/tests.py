# Naglis Bumbulis (GitHub: nbCode-CS)
from datetime import date, time, timedelta

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from .forms import MeetingForm
from .models import Meeting


def make_meeting(user, title='Stand-up', days_ahead=1, **extra):
    fields = {
        'title': title,
        'date': date.today() + timedelta(days=days_ahead),
        'time': time(10, 0),
        'platform': 'zoom',
        'message': 'Daily catch-up',
        'created_by': user,
    }
    fields.update(extra)
    return Meeting.objects.create(**fields)


class MeetingModelTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user('alice', password='Str0ng-pass-123')

    def test_str_returns_title(self):
        meeting = make_meeting(self.user, title='Sprint review')
        self.assertEqual(str(meeting), 'Sprint review')

    def test_platform_display_name(self):
        meeting = make_meeting(self.user, platform='teams')
        self.assertEqual(meeting.get_platform_display(), 'Microsoft Teams')

    def test_meetings_are_deleted_with_their_creator(self):
        make_meeting(self.user)
        self.user.delete()
        self.assertEqual(Meeting.objects.count(), 0)


class MeetingFormTests(TestCase):
    def valid_data(self, **overrides):
        data = {
            'title': 'Planning',
            'date': (date.today() + timedelta(days=2)).isoformat(),
            'time': '14:30',
            'platform': 'in_person',
            'message': 'Bring the roadmap',
        }
        data.update(overrides)
        return data

    def test_valid_data_is_accepted(self):
        self.assertTrue(MeetingForm(data=self.valid_data()).is_valid())

    def test_created_by_is_not_a_form_field(self):
        self.assertNotIn('created_by', MeetingForm().fields)

    def test_title_is_required(self):
        form = MeetingForm(data=self.valid_data(title=''))
        self.assertFalse(form.is_valid())
        self.assertIn('title', form.errors)

    def test_unknown_platform_is_rejected(self):
        form = MeetingForm(data=self.valid_data(platform='carrier_pigeon'))
        self.assertFalse(form.is_valid())
        self.assertIn('platform', form.errors)

    def test_invalid_date_is_rejected(self):
        form = MeetingForm(data=self.valid_data(date='not-a-date'))
        self.assertFalse(form.is_valid())
        self.assertIn('date', form.errors)


class ScheduleViewTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user('alice', password='Str0ng-pass-123')
        self.client.force_login(self.user)

    def test_anonymous_user_is_redirected_to_login(self):
        self.client.logout()
        response = self.client.get(reverse('schedule_home'))
        self.assertEqual(response.status_code, 302)
        self.assertTrue(response.url.startswith('/login/'))

    def test_home_lists_upcoming_meetings_only(self):
        make_meeting(self.user, title='Tomorrow', days_ahead=1)
        make_meeting(self.user, title='Last week', days_ahead=-7)
        response = self.client.get(reverse('schedule_home'))
        self.assertEqual(response.status_code, 200)
        titles = [m.title for m in response.context['meetings']]
        self.assertEqual(titles, ['Tomorrow'])

    def test_home_orders_meetings_by_date_then_time(self):
        make_meeting(self.user, title='Later', days_ahead=3)
        make_meeting(self.user, title='Afternoon', days_ahead=1, time=time(15, 0))
        make_meeting(self.user, title='Morning', days_ahead=1, time=time(9, 0))
        response = self.client.get(reverse('schedule_home'))
        titles = [m.title for m in response.context['meetings']]
        self.assertEqual(titles, ['Morning', 'Afternoon', 'Later'])

    def test_weekly_view_shows_next_seven_days(self):
        make_meeting(self.user, title='In range', days_ahead=7)
        make_meeting(self.user, title='Too late', days_ahead=8)
        response = self.client.get(reverse('weekly_view'))
        titles = [m.title for m in response.context['meetings']]
        self.assertEqual(titles, ['In range'])

    def test_monthly_view_shows_next_thirty_days(self):
        make_meeting(self.user, title='In range', days_ahead=30)
        make_meeting(self.user, title='Too late', days_ahead=31)
        response = self.client.get(reverse('monthly_view'))
        titles = [m.title for m in response.context['meetings']]
        self.assertEqual(titles, ['In range'])

    def test_create_page_renders_form(self):
        response = self.client.get(reverse('create_meeting'))
        self.assertEqual(response.status_code, 200)
        self.assertIsInstance(response.context['form'], MeetingForm)

    def test_create_meeting_sets_creator_and_redirects(self):
        response = self.client.post(reverse('create_meeting'), {
            'title': 'Retro',
            'date': (date.today() + timedelta(days=1)).isoformat(),
            'time': '16:00',
            'platform': 'teams',
            'message': 'What went well',
        })
        self.assertRedirects(response, reverse('schedule_home'))
        meeting = Meeting.objects.get(title='Retro')
        self.assertEqual(meeting.created_by, self.user)

    def test_invalid_create_does_not_save(self):
        response = self.client.post(reverse('create_meeting'), {'title': ''})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(Meeting.objects.count(), 0)
        self.assertTrue(response.context['form'].errors)


class DeleteMeetingTests(TestCase):
    def setUp(self):
        self.owner = User.objects.create_user('alice', password='Str0ng-pass-123')
        self.other = User.objects.create_user('bob', password='Str0ng-pass-456')
        self.meeting = make_meeting(self.owner)
        self.url = reverse('delete_meeting', args=[self.meeting.id])

    def test_creator_sees_confirmation_page(self):
        self.client.force_login(self.owner)
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertTrue(Meeting.objects.filter(id=self.meeting.id).exists())

    def test_creator_can_delete_with_post(self):
        self.client.force_login(self.owner)
        response = self.client.post(self.url)
        self.assertRedirects(response, reverse('schedule_home'))
        self.assertFalse(Meeting.objects.filter(id=self.meeting.id).exists())

    def test_other_user_gets_404_and_meeting_is_kept(self):
        self.client.force_login(self.other)
        self.assertEqual(self.client.get(self.url).status_code, 404)
        self.assertEqual(self.client.post(self.url).status_code, 404)
        self.assertTrue(Meeting.objects.filter(id=self.meeting.id).exists())

    def test_anonymous_user_cannot_delete(self):
        response = self.client.post(self.url)
        self.assertEqual(response.status_code, 302)
        self.assertTrue(Meeting.objects.filter(id=self.meeting.id).exists())

    def test_delete_button_only_shown_to_creator(self):
        self.client.force_login(self.other)
        response = self.client.get(reverse('schedule_home'))
        self.assertNotContains(response, self.url)
        self.client.force_login(self.owner)
        response = self.client.get(reverse('schedule_home'))
        self.assertContains(response, self.url)
