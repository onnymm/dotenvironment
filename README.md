## Environment variables

Use `DotEnvironment` to read environment variables, convert them to Python
types, and provide defaults in one place. The package loads `.env` on import.

### Installation

Requires Python 3.10 or later.

```bash
pip install dotenvironment
```

### Usage

```py
from dotenvironment import DotEnvironment

env = DotEnvironment()
DB_PORT = env.variable('DB_PORT', int)
```

### Prefixes

Use a prefix to avoid name collisions in larger projects. Both the prefix
and the variable name must be uppercase.

```py
env = DotEnvironment('ONNYMM_')
DB_PORT = env.variable('DB_PORT', int)  # Reads ONNYMM_DB_PORT
```

### Default values

Pass a default as the third positional argument to use it when the variable
is missing.

```py
DB_PORT = env.variable('DB_PORT', int, 5432)
```

Omit the default or pass `...` to require the variable. Both calls raise
`EnvironmentVariableNotDefined` if the variable is missing.

```py
DB_PORT = env.variable('DB_PORT', int)
DB_PORT = env.variable('DB_PORT', int, ...)
```

A callable default runs only when the variable is missing. This lets you
defer expensive computations. Defaults are used directly without casting.

```py
from datetime import date

DATE = env.variable('DATE', date.fromisoformat, date.today)
```

### Casting

Environment values arrive as strings. Omit the second argument to keep
the string or pass a type to convert it.

```py
DB_PORT = env.variable('DB_PORT')       # '5432'
DB_PORT = env.variable('DB_PORT', str)  # '5432'
DB_PORT = env.variable('DB_PORT', int)  # 5432
```

You can also pass a function that accepts a string.

```py
truthy_values = {'1', 'true', 'True', 'TRUE'}
DEBUG_MODE = env.variable('DEBUG', lambda v: v in truthy_values)
```

Use `CastFunction` to annotate a reusable conversion function.

```py
from dotenvironment.types import CastFunction

cast_fn: CastFunction[bool] = lambda v: v in truthy_values
DEBUG_MODE = env.variable('DEBUG', cast_fn)
```

### Debugging

Print the instance to inspect loaded variables. The `(default)` marker
indicates that a variable was missing and its default was used.

```py
env = DotEnvironment('ONNYMM_')
DB_USER = env.variable('DB_USER', str)
DB_PORT = env.variable('DB_PORT', int, 5432)
print(env)
# DotEnvironment([<ONNYMM_DB_USER[<class 'str'>]= 'root'>, <ONNYMM_DB_PORT[<class 'int'>]= 5432 (default)>])
```

Access loaded values by name with or without the prefix. Access is
read-only. Looking up an unloaded key raises `KeyError`.

```py
print(env['DB_PORT'])
print(env['ONNYMM_DB_PORT'])
```

Use `in` to check whether a variable has been loaded.

```py
'DB_PORT' in env
'ONNYMM_DB_PORT' in env
```
