import dotenv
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

# Load environment variables from .env
dotenv.load_dotenv()

class DotEnvironment():
    """
    ## Environment variables

    Use `DotEnvironment` to read environment variables, convert them to Python
    types, and provide defaults in one place. The package loads `.env` on import.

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

    You can also pass a function that accepts a string.

    >>> truthy_values = {'1', 'true', 'True', 'TRUE'}
    >>> DEBUG_MODE = env.variable('DEBUG', lambda v: v in truthy_values)

    Use `CastFunction` to annotate a reusable conversion function.

    >>> from dotenvironment.types import CastFunction
    >>> cast_fn: CastFunction[bool] = lambda v: v in truthy_values
    >>> DEBUG_MODE = env.variable('DEBUG', cast_fn)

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
    ) -> None:

        # Validate the prefix
        self._validate_prefix(prefix)

        # Initialize the instance
        self._prefix = prefix
        self._stored_variables = {}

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

        You can also pass a function that accepts a string.

        >>> truthy_values = {'1', 'true', 'True', 'TRUE'}
        >>> DEBUG_MODE = env.variable('DEBUG', lambda v: v in truthy_values)

        Use `CastFunction` to annotate a reusable conversion function.

        >>> from dotenvironment.types import CastFunction
        >>> cast_fn: CastFunction[bool] = lambda v: v in truthy_values
        >>> DEBUG_MODE = env.variable('DEBUG', cast_fn)
        """

        # Load the variable
        variable = _VariableConfig(self._prefix, name, cast, default)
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
