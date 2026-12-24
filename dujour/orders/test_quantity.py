from django.test import TestCase

from dujour.orders.forms import AddItemForm
from dujour.restaurants.models import Restaurant


class QuantityTests(TestCase):
    """Zero and negative quantities used to be accepted (and produced negative prices)."""

    def test_quantity_must_be_at_least_one(self):
        restaurant = Restaurant.objects.create(name='Soup Place')
        for quantity in (0, -5):
            with self.subTest(quantity=quantity):
                form = AddItemForm({'restaurant_id': restaurant.id, 'quantity': quantity})
                self.assertFalse(form.is_valid())
                self.assertIn('quantity', form.errors)
