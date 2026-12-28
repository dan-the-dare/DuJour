import datetime
from decimal import Decimal

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from dujour.orders.models import Order
from dujour.restaurants.models import Restaurant


class FreeTextOrderTests(TestCase):
    """The text entry form allows orders with no menu item; str() and price used to crash."""

    def setUp(self):
        self.order = Order.objects.create(
            order_date=datetime.date.today(),
            user=User.objects.create_user('alice', password='pw'),
            restaurant=Restaurant.objects.create(name='Soup Place'),
            menu_item=None, quantity=2, comments='surprise me')

    def test_str_without_menu_item(self):
        self.assertEqual(str(self.order), 'Custom order')

    def test_extended_price_without_menu_item_is_zero(self):
        self.assertEqual(self.order.extended_price(), Decimal('0'))


class FreeTextOrderPagesTests(TestCase):
    """Pages that list a free-text order (no menu item) must render."""

    def test_cart_and_order_list_render_with_a_free_text_order(self):
        user = User.objects.create_user('alice', password='pw')
        Order.objects.create(order_date=datetime.date.today(), user=user,
                             restaurant=Restaurant.objects.create(name='Soup Place'),
                             menu_item=None, quantity=1, comments='surprise me')
        self.client.force_login(user)
        for name in ('cart', 'list_orders'):
            with self.subTest(page=name):
                self.assertEqual(self.client.get(reverse(name)).status_code, 200)
