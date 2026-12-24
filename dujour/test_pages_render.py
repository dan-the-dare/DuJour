import datetime
import io
import shutil
import tempfile
from decimal import Decimal

from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.urls import reverse
from PIL import Image

from dujour.restaurants.models import DayRestaurant, Menu, MenuItem, Restaurant


MEDIA = tempfile.mkdtemp()


def tiny_png():
    buf = io.BytesIO()
    Image.new('RGB', (4, 4)).save(buf, 'PNG')
    return SimpleUploadedFile('menu.png', buf.getvalue())


@override_settings(MEDIA_ROOT=MEDIA)
class PagesRenderTests(TestCase):
    """Several templates did {% load staticfiles %} (removed in Django 3.0) and crashed on render."""

    def setUp(self):
        self.client.force_login(User.objects.create_user('alice', password='pw', is_staff=True))
        restaurant = Restaurant.objects.create(name='Soup Place')
        DayRestaurant.objects.create(restaurant=restaurant, day_of_week=datetime.date.today().weekday())
        menu = Menu.objects.create(restaurant=restaurant, file=tiny_png())
        MenuItem.objects.create(menu=menu, name='Tomato Soup', price=Decimal('5.50'))
        self.urls = {
            'text entry': reverse('text_place_order'),
            'autofill entry': reverse('autofill_place_order'),
            'graphical entry': reverse('graphical_place_order', args=[restaurant.id]),
            'menu editor': reverse('menu_admin_menu', args=[menu.id]),
        }

    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        shutil.rmtree(MEDIA, ignore_errors=True)

    def test_pages_render(self):
        for name, url in self.urls.items():
            with self.subTest(page=name):
                self.assertEqual(self.client.get(url).status_code, 200)
