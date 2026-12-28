import io
import shutil
import tempfile

from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.urls import reverse
from PIL import Image

from dujour.restaurants.models import Menu, Restaurant

MEDIA = tempfile.mkdtemp()


def tiny_png(name):
    buf = io.BytesIO()
    Image.new('RGB', (4, 4)).save(buf, 'PNG')
    return SimpleUploadedFile(name, buf.getvalue())


@override_settings(MEDIA_ROOT=MEDIA)
class GraphicalMenuLookupTests(TestCase):
    """The view used .get() for the restaurant and its menu, so odd data meant a 500."""

    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        shutil.rmtree(MEDIA, ignore_errors=True)

    def setUp(self):
        self.client.force_login(User.objects.create_user('alice', password='pw'))
        self.restaurant = Restaurant.objects.create(name='Soup Place')

    def get(self, restaurant_id):
        return self.client.get(reverse('graphical_place_order', args=[restaurant_id]))

    def test_unknown_restaurant_is_404(self):
        self.assertEqual(self.get(999).status_code, 404)

    def test_restaurant_without_menu_is_404(self):
        self.assertEqual(self.get(self.restaurant.id).status_code, 404)

    def test_restaurant_with_several_menus_still_renders(self):
        Menu.objects.create(restaurant=self.restaurant, file=tiny_png('a.png'))
        Menu.objects.create(restaurant=self.restaurant, file=tiny_png('b.png'))
        self.assertEqual(self.get(self.restaurant.id).status_code, 200)
