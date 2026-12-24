from django.core.exceptions import ValidationError
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import SimpleTestCase, TestCase

from dujour.restaurants.models import Restaurant, validate_file_extension


class ValidateFileExtensionTests(SimpleTestCase):
    def test_png_and_jpg_are_allowed(self):
        validate_file_extension(SimpleUploadedFile('menu.png', b'x'))
        validate_file_extension(SimpleUploadedFile('menu.jpg', b'x'))

    def test_other_extensions_are_rejected(self):
        with self.assertRaises(ValidationError):
            validate_file_extension(SimpleUploadedFile('menu.pdf', b'x'))


class RestaurantTests(TestCase):
    def test_str_is_name(self):
        self.assertEqual(str(Restaurant(name='Soup Place')), 'Soup Place')

    def test_is_active_by_default(self):
        self.assertTrue(Restaurant.objects.create(name='Soup Place').is_active)
