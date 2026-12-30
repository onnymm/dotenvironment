## Environment variables

Use `DotEnvironment` to read environment variables, convert them to Python
types, and provide defaults in one place. Importing the package leaves the
environment unchanged. Each `DotEnvironment` instance loads `.env` after
validating its prefix.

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

### Environment files

By default, `DotEnvironment()` looks for `.env` in the working directory and
its parents. Existing process variables take precedence over this file.

Pass a string or a path object as `env_file` to select a specific file.

```py
dev = DotEnvironment('APP_', env_file='.env.dev')
test = DotEnvironment('APP_', env_file='.env.test')

dev_port = dev.variable('PORT', int)    # APP_PORT from .env.dev
test_port = test.variable('PORT', int)  # APP_PORT from .env.test
```

An explicit file takes precedence over process variables. Missing keys
fall back to the process environment, then to the supplied default.
Each instance reads its file once and keeps its values private. Creating
an instance does not populate `os.environ` or affect other instances.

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

### Boolean values

Python's `bool('false')` returns `True` because the string is nonempty.
Pass `parse_bool` to interpret the text as a boolean.

```py
from dotenvironment import parse_bool

DEBUG_MODE = env.variable('DEBUG', parse_bool, False)
```

Matching ignores case and surrounding whitespace.

- `true`, `1`, `yes`, and `on` return `True`.
- `false`, `0`, `no`, and `off` return `False`.

Any other string, including an empty string, raises `ValueError`.
The default applies only when the variable is missing.

### Custom conversions

You can pass any function that accepts a string. Use `CastFunction`
to annotate a reusable conversion function.

```py
from dotenvironment import CastFunction

cast_fn: CastFunction[str] = lambda value: value.strip()
DB_USER = env.variable('DB_USER', cast_fn)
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
