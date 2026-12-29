def parse_bool(
    value: str,
) -> bool:
    """
    Parse a boolean string, ignoring case and surrounding whitespace.

    Accept `true`, `1`, `yes`, and `on` as True and `false`, `0`, `no`,
    and `off` as False. Raise ValueError for any other string.

    >>> parse_bool('Yes')
    True
    >>> parse_bool('OFF')
    False
    """
    normalized = value.strip().lower()

    if normalized in {'true', '1', 'yes', 'on'}:
        return True
    if normalized in {'false', '0', 'no', 'off'}:
        return False

    raise ValueError('Expected a boolean value: true, 1, yes, on, false, 0, no, or off.')
