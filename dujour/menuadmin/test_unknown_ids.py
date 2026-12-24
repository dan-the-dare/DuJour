from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from dujour.menuadmin.forms import CreateItemAndRegionForm, DeleteItemAndRegionForm, UpdateItemAndRegionForm

REGION = {'sw_lat': 1, 'sw_lng': 2, 'ne_lat': 3, 'ne_lng': 4, 'menu_item_name': 'x', 'menu_item_price': '1'}


class UnknownIdTests(TestCase):
    """Unknown ids used to raise DoesNotExist (HTTP 500) instead of validation errors / 404."""

    def test_create_with_unknown_menu_is_invalid(self):
        form = CreateItemAndRegionForm({'menu_id': 999, **REGION})
        self.assertFalse(form.is_valid())
        self.assertIn('menu_id', form.errors)

    def test_update_with_unknown_region_is_invalid(self):
        form = UpdateItemAndRegionForm({'region_id': 999, **REGION})
        self.assertFalse(form.is_valid())
        self.assertIn('region_id', form.errors)

    def test_delete_with_unknown_region_is_invalid(self):
        form = DeleteItemAndRegionForm({'region_id': 999})
        self.assertFalse(form.is_valid())
        self.assertIn('region_id', form.errors)

    def test_load_region_with_unknown_id_is_404(self):
        self.client.force_login(User.objects.create_user('alice', password='pw', is_staff=True))
        response = self.client.get(reverse('menu_admin_load_region'), {'menu_item_region_id': 999})
        self.assertEqual(response.status_code, 404)
