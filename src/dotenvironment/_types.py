from typing import (
    Callable,
    TypeVar,
)

# Generic type
_T = TypeVar('_T')

# Type alias for a conversion function
CastFunction = Callable[[str], _T]
"""
### Casting function
Use this alias to annotate a function passed to `DotEnvironment.variable`.
The function takes a string and returns a value of the specified type.

>>> truthy_values = {'1', 'true', 'True', 'TRUE'}
>>> fn: CastFunction[bool] = lambda v: v in truthy_values

The equivalent named function is:

>>> def fn(v: str) -> bool:
...     return v in truthy_values

>>> DEBUG_MODE = env.variable('DEBUG', fn, False)
"""
