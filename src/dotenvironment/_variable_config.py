from collections.abc import Mapping
from typing import (
    Callable,
    Generic,
)
from types import EllipsisType
from ._errors import (
    EnvironmentVariableNotDefined,
    VariableNameMustBeUpperCaseError,
)
from ._types import (
    _T,
    CastFunction,
)

class _VariableConfig(Generic[_T]):

    def __init__(
        self,
        environment: Mapping[str, str],
        prefix: str,
        name: str,
        cast: type[_T] | CastFunction[_T],
        default: _T | Callable[[], _T] | EllipsisType = ...
    ) -> None:

        # Validate the variable name
        self._validate_name(name)

        # Store the arguments
        self._name = name
        self._cast = cast
        self._default = default
        self._prefix = prefix

        # Build the full environment variable name
        self._variable_name = f'{self._prefix}{self._name}'
        # Load the variable
        self._load(environment)

    def _validate_name(
        self,
        name: str,
    ) -> None:

        # Check that the name is uppercase
        if name != name.upper():
            # Reject invalid names
            raise VariableNameMustBeUpperCaseError('The environment variable name must be uppercase.')

    def _load(
        self,
        environment: Mapping[str, str],
    ) -> None:

        # Read the environment variable
        environment_value = environment.get(self._variable_name)
        # Only a missing variable triggers the default
        if environment_value is None:
            # Resolve the default value
            value = self._get_default_var()
        # Use the value from the environment
        else:
            self._default_used = False
            # Apply the requested conversion
            value = self._cast_value(environment_value)

        # Store the resolved value
        self.value = value

    def _get_default_var(
        self,
    ) -> _T:

        # An ellipsis marks a required variable
        if isinstance(self._default, EllipsisType):
            # Report the missing variable
            raise EnvironmentVariableNotDefined(f'Variable {self._variable_name!r} is not defined.')
        # Resolve the supplied default
        else:
            # Check for a default factory
            if callable(self._default):
                # Call the factory only when needed
                value: _T = self._default()
            # Handle a literal default
            else:
                # Use the default directly
                value = self._default

            # Record that the default was used
            self._default_used = True

            return value

    def _cast_value(
        self,
        variable_value: str,
    ) -> _T:

        # Convert the string value
        value = self._cast(variable_value)

        return value

    def __repr__(
        self,
    ) -> str:

        # Get the full variable name
        var_name = self._variable_name
        # Format the value
        var_value = repr(self.value)
        # Get the value type
        value_type = type(self.value)
        # Mark default values
        is_default = ' (default)' if self._default_used else ''
        # Build the representation
        repr_ = f'<{var_name}[{value_type}]= {var_value}{is_default}>'

        return repr_
