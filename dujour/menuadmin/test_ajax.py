from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from dujour.restaurants.models import Menu, MenuItemRegion, Restaurant

AJAX = {'HTTP_X_REQUESTED_WITH': 'XMLHttpRequest'}
REGION = {'sw_lat': 1.0, 'sw_lng': 2.0, 'ne_lat': 3.0, 'ne_lng': 4.0}


class AjaxViewTests(TestCase):
    """The menu editor posts via jQuery; these views used to crash on request.is_ajax()."""

    def setUp(self):
        self.client.force_login(User.objects.create_user('alice', password='pw', is_staff=True))
        self.menu = Menu.objects.create(restaurant=Restaurant.objects.create(name='Soup Place'), file='m.png')

    def create(self):
        return self.client.post(reverse('menu_admin_create_item_and_region'), {
            'menu_id': self.menu.id, 'menu_item_name': 'Soup', 'menu_item_price': '5', **REGION}, **AJAX)

    def test_create_returns_json_with_new_region_pk(self):
        response = self.create()
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()['pk'], MenuItemRegion.objects.get().pk)

    def test_update_returns_success_json(self):
        pk = self.create().json()['pk']
        response = self.client.post(reverse('menu_admin_update_item_and_region'), {
            'region_id': pk, 'menu_item_name': 'Chili', 'menu_item_price': '6', **REGION}, **AJAX)
        self.assertEqual(response.json(), {'status': 'success'})
        self.assertEqual(MenuItemRegion.objects.get().menu_item.name, 'Chili')

    def test_delete_returns_success_json(self):
        pk = self.create().json()['pk']
        response = self.client.post(reverse('menu_admin_delete_item_and_region'), {'region_id': pk}, **AJAX)
        self.assertEqual(response.json(), {'status': 'success'})
        self.assertFalse(MenuItemRegion.objects.exists())
