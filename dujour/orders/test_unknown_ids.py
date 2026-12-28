from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from dujour.orders.forms import AddItemForm
from dujour.orders.models import Order
from dujour.restaurants.models import Restaurant


class UnknownIdTests(TestCase):
    """Unknown restaurant/menu item ids used to raise DoesNotExist (HTTP 500) instead of a form error."""

    def setUp(self):
        self.restaurant = Restaurant.objects.create(name='Soup Place')

    def test_unknown_restaurant_is_a_form_error(self):
        form = AddItemForm({'restaurant_id': 999, 'quantity': 1})
        self.assertFalse(form.is_valid())
        self.assertIn('restaurant_id', form.errors)

    def test_unknown_menu_item_is_a_form_error(self):
        form = AddItemForm({'restaurant_id': self.restaurant.id, 'menu_item_id': 999, 'quantity': 1})
        self.assertFalse(form.is_valid())
        self.assertIn('menu_item_id', form.errors)

    def test_graphical_entry_returns_400_for_unknown_restaurant(self):
        self.client.force_login(User.objects.create_user('alice', password='pw'))
        response = self.client.post(
            reverse('graphical_place_order', args=[self.restaurant.id]), {'restaurant_id': 999, 'quantity': 1})
        self.assertEqual(response.status_code, 400)
        self.assertFalse(Order.objects.exists())
