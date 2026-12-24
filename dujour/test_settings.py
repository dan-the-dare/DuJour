import importlib
import os
from unittest import mock

from django.test import SimpleTestCase

from dujour import settings


def load_settings(**env):
    """Re-import the settings module with only the given environment variables set."""
    with mock.patch.dict(os.environ, env, clear=True):
        return importlib.reload(settings)


class SettingsTests(SimpleTestCase):
    def tearDown(self):
        importlib.reload(settings)

    def test_debug_is_off_by_default(self):
        self.assertFalse(load_settings(DJANGO_SECRET_KEY='x').DEBUG)

    def test_debug_can_be_enabled_for_dev_without_a_secret_key(self):
        loaded = load_settings(DJANGO_DEBUG='1')
        self.assertTrue(loaded.DEBUG)
        self.assertTrue(loaded.SECRET_KEY)

    def test_secret_key_comes_from_environment(self):
        self.assertEqual(load_settings(DJANGO_SECRET_KEY='abc').SECRET_KEY, 'abc')

    def test_production_refuses_to_start_without_secret_key(self):
        with self.assertRaises(KeyError):
            load_settings()

    def test_allowed_hosts_parsed_from_environment(self):
        loaded = load_settings(DJANGO_SECRET_KEY='x', DJANGO_ALLOWED_HOSTS='a.com,b.com')
        self.assertEqual(loaded.ALLOWED_HOSTS, ['a.com', 'b.com'])
