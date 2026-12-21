from dataclasses import dataclass, field
from datetime import date, datetime
from math import isfinite

from .exceptions import ValidationError

def check(condition, message):
    if not condition:
        raise ValidationError(message)

def check_id(value):
    check(
        isinstance(value, str)
        and value
        and not any(c.isspace() for c in value),
    )

def number(value):
    return type(value) in (float, int) and isfinite(value)
