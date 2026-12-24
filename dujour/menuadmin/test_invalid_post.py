from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from dujour.restaurants.models import MenuItemRegion


class InvalidPostTests(TestCase):
    """An invalid form used to raise ImproperlyConfigured (no template) instead of an error response."""

    def setUp(self):
        self.client.force_login(User.objects.create_user('alice', password='pw', is_staff=True))

    def test_invalid_posts_return_400_json_errors(self):
        for name in ('create', 'update', 'delete'):
            with self.subTest(view=name):
                response = self.client.post(reverse('menu_admin_%s_item_and_region' % name), {})
                self.assertEqual(response.status_code, 400)
                self.assertTrue(response.json())
        self.assertFalse(MenuItemRegion.objects.exists())
