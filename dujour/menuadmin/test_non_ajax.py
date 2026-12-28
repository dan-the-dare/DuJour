from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from dujour.restaurants.models import Menu, MenuItemRegion, Restaurant


class NonAjaxPostTests(TestCase):
    """A plain (non-AJAX) valid POST used to fail: the views had no success_url."""

    def setUp(self):
        self.client.force_login(User.objects.create_user('alice', password='pw', is_staff=True))
        self.menu = Menu.objects.create(restaurant=Restaurant.objects.create(name='Soup Place'), file='m.png')

    def test_create_redirects_to_menu_admin_index(self):
        response = self.client.post(reverse('menu_admin_create_item_and_region'), {
            'menu_id': self.menu.id, 'menu_item_name': 'Soup', 'menu_item_price': '5',
            'sw_lat': 1, 'sw_lng': 2, 'ne_lat': 3, 'ne_lng': 4})
        self.assertRedirects(response, reverse('menu_admin_index'))
        self.assertEqual(MenuItemRegion.objects.count(), 1)
