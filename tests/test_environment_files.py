import os
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from dotenvironment import DotEnvironment
from dotenvironment.errors import EnvironmentVariableNotDefined


class TestEnvironmentFiles(TestCase):

    def setUp(self) -> None:
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        environment = patch.dict(os.environ, {'APP_PORT': '8000'}, clear=True)
        environment.start()
        self.addCleanup(environment.stop)

    def test_custom_files_are_isolated(self) -> None:
        dev_file = self.root / '.env.dev'
        test_file = self.root / '.env.test'
        dev_file.write_text('APP_PORT=8001\nAPP_ONLY_DEV=yes\n', encoding='utf-8')
        test_file.write_text('APP_PORT=8002\nAPP_URL=localhost:${APP_PORT}\n', encoding='utf-8')

        dev = DotEnvironment('APP_', env_file=dev_file)
        test = DotEnvironment('APP_', env_file=str(test_file))
        dev_file.write_text('APP_PORT=9000\n', encoding='utf-8')

        self.assertEqual(test.variable('PORT', int), 8002)
        self.assertEqual(dev.variable('PORT', int), 8001)
        self.assertEqual(test.variable('URL'), 'localhost:8002')
        self.assertEqual(dev['APP_PORT'], 8001)
        self.assertEqual(test['PORT'], 8002)
        with self.assertRaises(EnvironmentVariableNotDefined):
            test.variable('ONLY_DEV')
        self.assertEqual(dict(os.environ), {'APP_PORT': '8000'})

    def test_default_and_custom_files_can_coexist(self) -> None:
        (self.root / '.env').write_text(
            'APP_PORT=8001\nAPP_URL=localhost:${APP_PORT}\n', encoding='utf-8'
        )
        custom_file = self.root / '.env.custom'
        custom_file.write_text('APP_URL=example.org\n', encoding='utf-8')
        with patch('os.getcwd', return_value=str(self.root)):
            default = DotEnvironment('APP_')
            custom = DotEnvironment('APP_', env_file=custom_file)

        self.assertEqual(default.variable('URL'), 'localhost:8000')
        self.assertEqual(default.variable('PORT', int), 8000)
        self.assertEqual(custom.variable('URL'), 'example.org')
        self.assertEqual(custom.variable('PORT', int), 8000)
        self.assertNotIn('APP_URL', os.environ)

    def test_disabled_loading_skips_files(self) -> None:
        os.environ['PYTHON_DOTENV_DISABLED'] = 'true'
        path = self.root / '.env'
        path.write_text('APP_PORT=1234\n', encoding='utf-8')
        self.assertEqual(DotEnvironment(env_file=path).variable('APP_PORT', int), 8000)
