import os
import sys
from unittest import TestCase
from unittest.mock import patch

from dotenvironment import DotEnvironment
from dotenvironment.errors import PrefixMustBeUpperCaseError


@patch.dict(os.environ, {}, clear=True)
class TestInitialization(TestCase):

    def test_import_does_not_load_dotenv(self) -> None:
        # Force a fresh import even if another test already imported the package.
        with (
            patch.dict(sys.modules),
            patch('dotenv.load_dotenv') as load_dotenv,
            patch('dotenv.find_dotenv', return_value='') as find_file,
        ):
            for name in list(sys.modules):
                if name == 'dotenvironment' or name.startswith('dotenvironment.'):
                    del sys.modules[name]

            import dotenvironment

            find_file.assert_not_called()
            load_dotenv.assert_not_called()
            dotenvironment.DotEnvironment()
            find_file.assert_called_once_with(usecwd=True)

    def test_loads_once_per_instance(self) -> None:
        with patch('dotenv.find_dotenv', return_value='') as find_file:
            env = DotEnvironment('APP_')
            find_file.assert_called_once_with(usecwd=True)
            env.variable('PORT', str, '5432')
            find_file.assert_called_once_with(usecwd=True)

            DotEnvironment()
            self.assertEqual(find_file.call_count, 2)

    def test_invalid_prefix_skips_loading(self) -> None:
        with patch('dotenv.find_dotenv', return_value='') as find_file:
            with self.assertRaises(PrefixMustBeUpperCaseError):
                DotEnvironment('invalid_')
            find_file.assert_not_called()
