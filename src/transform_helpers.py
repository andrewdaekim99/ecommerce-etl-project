from datetime import datetime
from plistlib import FMT_BINARY

def parse_timestamp(value, formats=None):
    """
    Convert a string timestamp to a python datetime.
    Returns None if the string is empty or unparseable.
    """
    if not value or not value.strip():
        return None
    if formats is None:
        formats = ['%Y-%m-%d %H:%M:%S', '%Y-%m=%dT%H:%M:%S']
    for fmt in formats:
        try:
            return datetime.strptime(value.strip(), fmt)
        except ValueError:
            continue
    return None # unparseable - caller decides what to do

def clean_string(value, max_length=None):
    """Strip whitespace, return None for empty strings."""
    if value is None:
        return None
    cleaned = value.strip()
    if not cleaned:
        return None
    if max_length and len(cleaned) > max_length:
        cleaned = cleaned[:max_length]
    return cleaned

def parse_decimal(value):
    """Convert string to float, return None if empty or invalid."""
    if not value or not value.strip():
        return None
    try:
        return float(value.strip())
    except ValueError:
        return None

def parse_int(value):
    """Convert string to int, return None if empty or invalid."""
    if not value or not value.strip():
        return None
    try:
        return int(value.strip())
    except ValueError:
        return None