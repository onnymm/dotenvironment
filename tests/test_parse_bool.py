import os
from unittest import TestCase
from unittest.mock import patch

from dotenvironment import DotEnvironment, parse_bool


class TestParseBool(TestCase):

    def test_valid_values(self) -> None:
        for expected, values in (
            (True, ('true', '1', 'yes', 'on')),
            (False, ('false', '0', 'no', 'off')),
        ):
            for value in values:
                for raw in (value, value.upper(), value.capitalize(), f' {value}\t'):
                    with self.subTest(raw=raw):
                        self.assertIs(parse_bool(raw), expected)

    def test_invalid_values(self) -> None:
        for raw in ('', '   ', '2', '-1', 'maybe', 'o ff', 'trueish'):
            with self.subTest(raw=raw):
                with self.assertRaises(ValueError):
                    parse_bool(raw)

    @patch.dict(os.environ, {'APP_DEBUG': 'FaLsE'}, clear=True)
    def test_variable_cast_and_default(self) -> None:
        with patch('dotenv.find_dotenv', return_value=''):
            env = DotEnvironment('APP_')
        self.assertIs(env.variable('DEBUG', parse_bool, True), False)
        self.assertIs(env['DEBUG'], False)
        self.assertIs(env.variable('MISSING', parse_bool, True), True)

    @patch.dict(os.environ, {'DEBUG': 'unknown'})
    def test_invalid_value_does_not_use_default(self) -> None:
        with patch('dotenv.find_dotenv', return_value=''):
            env = DotEnvironment()
        with self.assertRaises(ValueError):
            env.variable('DEBUG', parse_bool, False)
