import datetime
from decimal import Decimal

from django.contrib.auth.models import User
from django.test import TestCase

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
