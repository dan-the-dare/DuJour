import os
import re

from django.conf import settings
from django.test import SimpleTestCase


class DependencyTests(SimpleTestCase):
    def test_importers_dependency_is_declared(self):
        """importusers/importorders import pymssql at module level, so the Pipfile must declare it."""
        with open(os.path.join(settings.BASE_DIR, 'Pipfile')) as f:
            declared = set(re.findall(r'^([A-Za-z0-9_.-]+)\s*=', f.read(), re.M))
        self.assertIn('pymssql', {name.lower() for name in declared})
