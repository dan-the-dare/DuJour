from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse


class OrdersRootRouteTests(TestCase):
    def test_orders_root_redirects_to_restaurant_list(self):
        """/orders/ used to map to the graphical entry view without a restaurant_id (KeyError)."""
        self.client.force_login(User.objects.create_user('alice', password='pw'))
        response = self.client.get('/orders/')
        self.assertRedirects(response, reverse('graphical_list_restaurants'))
