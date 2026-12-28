import datetime
from decimal import Decimal

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from dujour.orders.models import Order
from dujour.restaurants.models import DayRestaurant, Menu, MenuItem, Restaurant

TODAY = datetime.date.today()


class HistoryViewTests(TestCase):
    """The history page offers one-click re-orders of an item (with its comments) from past days."""

    def setUp(self):
        self.user = User.objects.create_user('alice', password='pw')
        self.restaurant = Restaurant.objects.create(name='Soup Place')
        DayRestaurant.objects.create(restaurant=self.restaurant, day_of_week=TODAY.weekday())
        menu = Menu.objects.create(restaurant=self.restaurant, file='menu.png')
        self.soup = MenuItem.objects.create(menu=menu, name='Soup', price=Decimal('5'))
        self.salad = MenuItem.objects.create(menu=menu, name='Salad', price=Decimal('6'))
        self.client.force_login(self.user)

    def order(self, item, days_ago, user=None, restaurant=None):
        return Order.objects.create(
            order_date=TODAY - datetime.timedelta(days=days_ago), user=user or self.user,
            restaurant=restaurant or self.restaurant, menu_item=item, quantity=1)

    def past_orders(self):
        return list(self.client.get(reverse('history_place_order')).context['past_orders'])

    def test_most_ordered_item_comes_first_with_its_count(self):
        self.order(self.salad, 1)
        self.order(self.soup, 2)
        self.order(self.soup, 3)
        rows = self.past_orders()
        self.assertEqual([(r['menu_item__name'], r['times_ordered']) for r in rows],
                         [('Soup', 2), ('Salad', 1)])

    def test_todays_orders_are_not_history(self):
        self.order(self.soup, 0)
        self.assertEqual(self.past_orders(), [])

    def test_only_my_orders_from_todays_restaurants(self):
        self.order(self.soup, 1, user=User.objects.create_user('bob', password='pw'))
        other = Restaurant.objects.create(name='Closed Today')
        self.order(self.soup, 1, restaurant=other)
        self.assertEqual(self.past_orders(), [])

    def test_shows_at_most_five_entries(self):
        menu = self.soup.menu
        for i in range(7):
            self.order(MenuItem.objects.create(menu=menu, name='Item %d' % i, price=Decimal('1')), 1)
        self.assertEqual(len(self.past_orders()), 5)
