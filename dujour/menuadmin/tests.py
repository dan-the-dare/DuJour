from decimal import Decimal

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from dujour.menuadmin.forms import CreateItemAndRegionForm, DeleteItemAndRegionForm, UpdateItemAndRegionForm
from dujour.restaurants.models import Menu, MenuItem, MenuItemRegion, Restaurant

REGION = {'sw_lat': 1.0, 'sw_lng': 2.0, 'ne_lat': 3.0, 'ne_lng': 4.0}


class MenuAdminTestCase(TestCase):
    @classmethod
    def setUpTestData(cls):
        restaurant = Restaurant.objects.create(name='Soup Place')
        cls.menu = Menu.objects.create(restaurant=restaurant, file='menu.png')

    def create_region(self, name='Tomato Soup', price='5.50'):
        form = CreateItemAndRegionForm({'menu_id': self.menu.id, 'menu_item_name': name,
                                        'menu_item_price': price, **REGION})
        self.assertTrue(form.is_valid(), form.errors)
        return MenuItemRegion.objects.get(pk=form.create_item_and_region())


class ItemAndRegionFormTests(MenuAdminTestCase):
    def test_create_makes_item_and_region(self):
        region = self.create_region()
        self.assertEqual(region.menu_item.name, 'Tomato Soup')
        self.assertEqual(region.menu_item.price, Decimal('5.50'))
        self.assertEqual(region.menu_item.menu, self.menu)
        self.assertEqual((region.sw_lat, region.ne_lng), (1.0, 4.0))

    def test_update_changes_item_and_region(self):
        region = self.create_region()
        form = UpdateItemAndRegionForm({'region_id': region.id, 'menu_item_name': 'Chili',
                                        'menu_item_price': '7', **REGION, 'ne_lat': 9.0})
        self.assertTrue(form.is_valid(), form.errors)
        form.update_item_and_region()

        region.refresh_from_db()
        self.assertEqual(region.menu_item.name, 'Chili')
        self.assertEqual(region.menu_item.price, Decimal('7'))
        self.assertEqual(region.ne_lat, 9.0)

    def test_delete_removes_item_and_region(self):
        region = self.create_region()
        form = DeleteItemAndRegionForm({'region_id': region.id})
        self.assertTrue(form.is_valid())
        form.delete_item_and_region()

        self.assertFalse(MenuItemRegion.objects.exists())
        self.assertFalse(MenuItem.objects.exists())

    def test_create_requires_valid_coordinates(self):
        form = CreateItemAndRegionForm({'menu_id': self.menu.id, 'menu_item_name': 'x',
                                        'menu_item_price': '1', **REGION, 'sw_lat': 'north'})
        self.assertFalse(form.is_valid())


class MenuAdminViewTests(MenuAdminTestCase):
    def setUp(self):
        self.client.force_login(User.objects.create_user('alice', password='pw', is_staff=True))

    def test_login_required(self):
        self.client.logout()
        self.assertEqual(self.client.get(reverse('menu_admin_index')).status_code, 302)

    def test_index_lists_restaurants(self):
        response = self.client.get(reverse('menu_admin_index'))
        self.assertContains(response, 'Soup Place')

    def test_load_region_returns_region_and_item_json(self):
        region = self.create_region()
        response = self.client.get(reverse('menu_admin_load_region'), {'menu_item_region_id': region.id})

        data = response.json()['data']
        self.assertEqual(data['region']['id'], region.id)
        self.assertEqual(data['region']['sw_lat'], 1.0)
        self.assertEqual(data['menu_item']['name'], 'Tomato Soup')
