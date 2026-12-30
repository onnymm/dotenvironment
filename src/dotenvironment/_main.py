import dotenv
import os
from collections import ChainMap
from dotenv.main import DotEnv
from typing import (
    Any,
    Callable,
)
from types import EllipsisType
from ._errors import PrefixMustBeUpperCaseError
from ._types import (
    _T,
    CastFunction,
)
from ._variable_config import _VariableConfig


class DotEnvironment():
    """
    ## Environment variables

    Use `DotEnvironment` to read environment variables, convert them to Python
    types, and provide defaults in one place. Importing the package leaves the
    environment unchanged. Each instance reads its file after validating its prefix.

    By default, system variables take precedence over `.env`. Pass `env_file`
    to give a specific file priority without changing the process environment.

    >>> dev = DotEnvironment('APP_', env_file='.env.dev')
    >>> test = DotEnvironment('APP_', env_file='.env.test')

    ### Usage

    >>> from dotenvironment import DotEnvironment
    >>> env = DotEnvironment()
    >>> DB_PORT = env.variable('DB_PORT', int)

    ### Prefixes

    Use a prefix to avoid name collisions in larger projects. Both the prefix
    and the variable name must be uppercase.

    >>> env = DotEnvironment('ONNYMM_')
    >>> DB_PORT = env.variable('DB_PORT', int)  # Reads ONNYMM_DB_PORT

    ### Default values

    Pass a default as the third positional argument to use it when the variable
    is missing.

    >>> DB_PORT = env.variable('DB_PORT', int, 5432)

    Omit the default or pass `...` to require the variable. Both calls raise
    `EnvironmentVariableNotDefined` if the variable is missing.

    >>> DB_PORT = env.variable('DB_PORT', int)
    >>> DB_PORT = env.variable('DB_PORT', int, ...)

    A callable default runs only when the variable is missing. This lets you
    defer expensive computations. Defaults are used directly without casting.

    >>> from datetime import date
    >>> DATE = env.variable('DATE', date.fromisoformat, date.today)

    ### Casting

    Environment values arrive as strings. Omit the second argument to keep
    the string or pass a type to convert it.

    >>> DB_PORT = env.variable('DB_PORT')       # '5432'
    >>> DB_PORT = env.variable('DB_PORT', str)  # '5432'
    >>> DB_PORT = env.variable('DB_PORT', int)  # 5432

    ### Boolean values

    Python's `bool('false')` returns `True` because the string is nonempty.
    Pass `parse_bool` to interpret the text as a boolean.

    >>> from dotenvironment import parse_bool
    >>> DEBUG_MODE = env.variable('DEBUG', parse_bool, False)

    Matching ignores case and surrounding whitespace.

    - `true`, `1`, `yes`, and `on` return `True`.
    - `false`, `0`, `no`, and `off` return `False`.

    Any other string, including an empty string, raises `ValueError`.
    The default applies only when the variable is missing.

    ### Custom conversions

    You can pass any function that accepts a string. Use `CastFunction`
    to annotate a reusable conversion function.

    >>> from dotenvironment import CastFunction
    >>> cast_fn: CastFunction[str] = lambda value: value.strip()
    >>> DB_USER = env.variable('DB_USER', cast_fn)

    ### Debugging

    Print the instance to inspect loaded variables. The `(default)` marker
    indicates that a variable was missing and its default was used.

    >>> env = DotEnvironment('ONNYMM_')
    >>> DB_USER = env.variable('DB_USER', str)
    >>> DB_PORT = env.variable('DB_PORT', int, 5432)
    >>> print(env)
    >>> # DotEnvironment([<ONNYMM_DB_USER[<class 'str'>]= 'root'>, <ONNYMM_DB_PORT[<class 'int'>]= 5432 (default)>])

    Access loaded values by name with or without the prefix. Access is
    read-only. Looking up an unloaded key raises `KeyError`.

    >>> print(env['DB_PORT'])
    >>> print(env['ONNYMM_DB_PORT'])

    Use `in` to check whether a variable has been loaded.

    >>> 'DB_PORT' in env
    >>> 'ONNYMM_DB_PORT' in env
    """
    _stored_variables: dict[str, _VariableConfig]

    def __init__(
        self,
        prefix: str = '',
        env_file: str | os.PathLike[str] | None = None,
    ) -> None:

        # Validate the prefix
        self._validate_prefix(prefix)

        # Initialize the instance
        self._prefix = prefix
        self._stored_variables = {}

        self._environment = self._load_environment(env_file)

    def _load_environment(
        self,
        env_file: str | os.PathLike[str] | None,
    ) -> ChainMap[str, str]:
        if os.getenv('PYTHON_DOTENV_DISABLED', '').casefold() in {'1', 'true', 't', 'yes', 'y'}:
            return ChainMap(os.environ)

        # Keep interpolation and lookup precedence consistent.
        custom = env_file is not None
        path = env_file if custom else dotenv.find_dotenv(usecwd=True)
        values = DotEnv(path, encoding='utf-8', override=custom).dict()
        file_values = {key: value for key, value in values.items() if value is not None}

        if custom:
            return ChainMap(file_values, os.environ)
        return ChainMap(os.environ, file_values)

    def variable(
        self,
        name: str,
        cast: type[_T] | CastFunction[_T] = str,
        default: _T | Callable[[], _T] | EllipsisType = ...,
    ) -> _T:
        """
        ## Load an environment variable

        Read the prefixed name, cast its value, and store the result.

        ### Usage

        >>> from dotenvironment import DotEnvironment
        >>> env = DotEnvironment()
        >>> DB_PORT = env.variable('DB_PORT', int)

        ### Prefixes

        Use a prefix to avoid name collisions in larger projects. Both the prefix
        and the variable name must be uppercase.

        >>> env = DotEnvironment('ONNYMM_')
        >>> DB_PORT = env.variable('DB_PORT', int)  # Reads ONNYMM_DB_PORT

        ### Default values

        Pass a default as the third positional argument to use it when the variable
        is missing.

        >>> DB_PORT = env.variable('DB_PORT', int, 5432)

        Omit the default or pass `...` to require the variable. Both calls raise
        `EnvironmentVariableNotDefined` if the variable is missing.

        >>> DB_PORT = env.variable('DB_PORT', int)
        >>> DB_PORT = env.variable('DB_PORT', int, ...)

        A callable default runs only when the variable is missing. This lets you
        defer expensive computations. Defaults are used directly without casting.

        >>> from datetime import date
        >>> DATE = env.variable('DATE', date.fromisoformat, date.today)

        ### Casting

        Environment values arrive as strings. Omit the second argument to keep
        the string or pass a type to convert it.

        >>> DB_PORT = env.variable('DB_PORT')       # '5432'
        >>> DB_PORT = env.variable('DB_PORT', str)  # '5432'
        >>> DB_PORT = env.variable('DB_PORT', int)  # 5432

        ### Boolean values

        Python's `bool('false')` returns `True` because the string is nonempty.
        Pass `parse_bool` to interpret the text as a boolean.

        >>> from dotenvironment import parse_bool
        >>> DEBUG_MODE = env.variable('DEBUG', parse_bool, False)

        Matching ignores case and surrounding whitespace.

        - `true`, `1`, `yes`, and `on` return `True`.
        - `false`, `0`, `no`, and `off` return `False`.

        Any other string, including an empty string, raises `ValueError`.
        The default applies only when the variable is missing.

        ### Custom conversions

        You can pass any function that accepts a string. Use `CastFunction`
        to annotate a reusable conversion function.

        >>> from dotenvironment import CastFunction
        >>> cast_fn: CastFunction[str] = lambda value: value.strip()
        >>> DB_USER = env.variable('DB_USER', cast_fn)
        """

        # Load the variable
        variable = _VariableConfig(self._environment, self._prefix, name, cast, default)
        # Store it under its full name
        self._stored_variables[f'{self._prefix}{name}'] = variable

        return variable.value

    def _validate_prefix(
        self,
        prefix: str,
    ) -> None:

        # Check that the prefix is uppercase
        if prefix != prefix.upper():
            # Reject invalid prefixes
            raise PrefixMustBeUpperCaseError('The environment variable prefix must be uppercase.')

    def __repr__(
        self,
    ) -> str:

        # Collect the loaded variables
        stored_values = self._stored_variables.values()
        # Build the summary
        summary = [var for var in stored_values]

        return f'DotEnvironment({summary})'

    def __getitem__(
        self,
        key: str,
    ) -> Any:

        # Check the exact key first
        if key in self._stored_variables:
            # Return the stored value
            return self._stored_variables[key].value

        # Apply the prefix
        prefixed = f'{self._prefix}{key}'
        # Check the prefixed key
        if prefixed in self._stored_variables:
            # Return the stored value
            return self._stored_variables[prefixed].value

        # Report an unknown key
        raise KeyError(f'Variable {key!r} is not defined in this environment.')

    def __contains__(
        self,
        key: str,
    ) -> bool:

        # Check the exact key
        key_exists = key in self._stored_variables
        # Check the prefixed key
        prefixed_exists = f'{self._prefix}{key}' in self._stored_variables

        # Accept either form
        return key_exists or prefixed_exists
