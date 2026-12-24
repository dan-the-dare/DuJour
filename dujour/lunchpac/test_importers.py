import sys
from unittest import mock

from django.core.management import call_command
from django.test import TestCase

from dujour.lunchpac.models import User


class ImporterTests(TestCase):
    """The importers used to wipe existing rows *before* connecting, so a bad connection lost data."""

    def setUp(self):
        User.objects.create(user_id=1, name='Old', username='old', email='old@x.com', admin=False)
        self.fake_pymssql = mock.MagicMock()  # pymssql isn't a project dependency
        patcher = mock.patch.dict(sys.modules, {'pymssql': self.fake_pymssql})
        patcher.start()
        self.addCleanup(patcher.stop)

    def run_import(self):
        call_command('importusers', 'server', 'user', 'pw', 'db')

    def test_failed_connection_keeps_existing_users(self):
        self.fake_pymssql.connect.side_effect = RuntimeError('cannot connect')
        with self.assertRaises(RuntimeError):
            self.run_import()
        self.assertEqual(User.objects.count(), 1)

    def test_successful_import_replaces_users(self):
        cursor = self.fake_pymssql.connect.return_value.cursor.return_value
        cursor.fetchone.side_effect = [(7, 'New Person', 'newp', None, 'new@x.com', True), None]
        self.run_import()
        self.assertEqual(list(User.objects.values_list('username', flat=True)), ['newp'])
