from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

MENU_ADMIN_URLS = [
    reverse('menu_admin_index'),
    reverse('menu_admin_create_item_and_region'),
    reverse('menu_admin_update_item_and_region'),
    reverse('menu_admin_delete_item_and_region'),
    reverse('menu_admin_load_region'),
]


class MenuAdminPermissionTests(TestCase):
    """Editing menus is for staff only; any logged-in user used to be allowed."""

    def test_non_staff_user_is_redirected_to_login(self):
        self.client.force_login(User.objects.create_user('alice', password='pw'))
        for url in MENU_ADMIN_URLS:
            with self.subTest(url=url):
                response = self.client.post(url)
                self.assertEqual(response.status_code, 302)
                self.assertIn('/admin/login/', response['Location'])

    def test_staff_user_can_open_menu_admin(self):
        self.client.force_login(User.objects.create_user('boss', password='pw', is_staff=True))
        self.assertEqual(self.client.get(reverse('menu_admin_index')).status_code, 200)
