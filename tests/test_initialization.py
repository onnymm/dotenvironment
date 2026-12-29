import sys
from unittest import TestCase
from unittest.mock import patch

from dotenvironment import DotEnvironment
from dotenvironment.errors import PrefixMustBeUpperCaseError


class TestInitialization(TestCase):

    def test_import_does_not_load_dotenv(self) -> None:
        # Force a fresh import even if another test already imported the package.
        with patch.dict(sys.modules), patch('dotenv.load_dotenv') as load_dotenv:
            for name in list(sys.modules):
                if name == 'dotenvironment' or name.startswith('dotenvironment.'):
                    del sys.modules[name]

            import dotenvironment

            load_dotenv.assert_not_called()
            dotenvironment.DotEnvironment()
            load_dotenv.assert_called_once_with()

    def test_loads_once_per_instance(self) -> None:
        with patch('dotenv.load_dotenv') as load_dotenv:
            env = DotEnvironment('APP_')
            load_dotenv.assert_called_once_with()
            env.variable('PORT', str, '5432')
            load_dotenv.assert_called_once_with()

            DotEnvironment()
            self.assertEqual(load_dotenv.call_count, 2)

    def test_invalid_prefix_skips_loading(self) -> None:
        with patch('dotenv.load_dotenv') as load_dotenv:
            with self.assertRaises(PrefixMustBeUpperCaseError):
                DotEnvironment('invalid_')
            load_dotenv.assert_not_called()
