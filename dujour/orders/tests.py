import datetime
from decimal import Decimal

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from dujour.orders.forms import AddItemForm
from dujour.orders.models import Order
from dujour.restaurants.models import Menu, MenuItem, Restaurant


class OrderTestCase(TestCase):
    """Shared fixtures: a user, a restaurant with one $5.50 menu item."""

    @classmethod
    def setUpTestData(cls):
        cls.user = User.objects.create_user('alice', password='pw')
        cls.restaurant = Restaurant.objects.create(name='Soup Place')
        menu = Menu.objects.create(restaurant=cls.restaurant, file='menu.png')
        cls.item = MenuItem.objects.create(menu=menu, name='Tomato Soup', price=Decimal('5.50'))

    def make_order(self, user=None, order_date=None, quantity=1):
        return Order.objects.create(
            order_date=order_date or datetime.date.today(),
            user=user or self.user,
            restaurant=self.restaurant,
            menu_item=self.item,
            quantity=quantity,
        )


class OrderModelTests(OrderTestCase):
    def test_extended_price_is_quantity_times_price(self):
        self.assertEqual(self.make_order(quantity=3).extended_price(), Decimal('16.50'))

    def test_str_is_menu_item_name(self):
        self.assertEqual(str(self.make_order()), 'Tomato Soup')


class AddItemFormTests(OrderTestCase):
    def test_add_item_creates_order_for_today(self):
        form = AddItemForm({'restaurant_id': self.restaurant.id, 'menu_item_id': self.item.id,
                            'quantity': 2, 'comments': 'no croutons'})
        self.assertTrue(form.is_valid())
        form.add_item(self.user)

        order = Order.objects.get()
        self.assertEqual(order.user, self.user)
        self.assertEqual(order.menu_item, self.item)
        self.assertEqual(order.quantity, 2)
        self.assertEqual(order.comments, 'no croutons')
        self.assertEqual(order.order_date, datetime.date.today())

    def test_menu_item_is_optional(self):
        form = AddItemForm({'restaurant_id': self.restaurant.id, 'quantity': 1})
        self.assertTrue(form.is_valid())
        form.add_item(self.user)
        self.assertIsNone(Order.objects.get().menu_item)

    def test_quantity_is_required(self):
        self.assertFalse(AddItemForm({'restaurant_id': self.restaurant.id}).is_valid())


class OrderViewTests(OrderTestCase):
    def test_login_required(self):
        response = self.client.get(reverse('cart'))
        self.assertEqual(response.status_code, 302)
        self.assertIn('/accounts/login/', response['Location'])

    def test_cart_shows_only_my_orders_from_today(self):
        mine = self.make_order()
        other_user = User.objects.create_user('bob', password='pw')
        self.make_order(user=other_user)
        self.make_order(order_date=datetime.date.today() - datetime.timedelta(days=1))

        self.client.force_login(self.user)
        response = self.client.get(reverse('cart'))

        self.assertEqual(list(response.context['object_list']), [mine])

    def test_text_entry_adds_order_and_redirects_to_cart(self):
        self.client.force_login(self.user)
        response = self.client.post(reverse('text_place_order'), {
            'restaurant_id': self.restaurant.id, 'menu_item_id': self.item.id, 'quantity': 1})

        self.assertRedirects(response, reverse('cart'))
        self.assertEqual(Order.objects.filter(user=self.user).count(), 1)

    def test_graphical_entry_returns_json_errors_for_bad_input(self):
        self.client.force_login(self.user)
        response = self.client.post(
            reverse('graphical_place_order', args=[self.restaurant.id]), {'quantity': 'abc'})
        self.assertEqual(response.status_code, 400)

    def test_update_order(self):
        order = self.make_order()
        self.client.force_login(self.user)
        self.client.post(reverse('update_order', args=[order.pk]), {'quantity': 4, 'comments': 'hot'})

        order.refresh_from_db()
        self.assertEqual((order.quantity, order.comments), (4, 'hot'))

    def test_cannot_update_or_delete_someone_elses_order(self):
        order = self.make_order(user=User.objects.create_user('bob', password='pw'))
        self.client.force_login(self.user)

        update = self.client.post(reverse('update_order', args=[order.pk]), {'quantity': 9})
        delete = self.client.post(reverse('delete_order', args=[order.pk]))

        self.assertEqual(update.status_code, 404)
        self.assertEqual(delete.status_code, 404)
        self.assertTrue(Order.objects.filter(pk=order.pk).exists())

    def test_delete_order(self):
        order = self.make_order()
        self.client.force_login(self.user)
        response = self.client.post(reverse('delete_order', args=[order.pk]))

        self.assertRedirects(response, reverse('cart'))
        self.assertFalse(Order.objects.filter(pk=order.pk).exists())

    def test_list_orders_shows_everyones_orders_for_today(self):
        self.make_order()
        self.make_order(user=User.objects.create_user('bob', password='pw'))
        self.make_order(order_date=datetime.date.today() - datetime.timedelta(days=1))

        self.client.force_login(self.user)
        response = self.client.get(reverse('list_orders'))

        self.assertEqual(len(response.context['object_list']), 2)
