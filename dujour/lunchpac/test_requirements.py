import os

from django.conf import settings
from django.test import SimpleTestCase


class RequirementsTests(SimpleTestCase):
    def test_importers_dependency_is_declared(self):
        """importusers/importorders import pymssql at module level but it was missing from requirements.txt."""
        with open(os.path.join(settings.BASE_DIR, 'requirements.txt')) as f:
            names = {line.split('==')[0].split('[')[0].strip().lower() for line in f if line.strip()}
        self.assertIn('pymssql', names)
