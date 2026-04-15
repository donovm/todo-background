"""
Utility functions for todo_background.

Contains color parsing, timezone handling, and common utilities.
"""

from datetime import datetime, date
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError


# Supported color names and their RGB values
COLOR_NAMES: dict[str, tuple[int, int, int]] = {
    "white": (255, 255, 255),
    "black": (0, 0, 0),
    "gray": (128, 128, 128),
    "red": (255, 0, 0),
    "green": (0, 255, 0),
    "blue": (0, 0, 255),
    "yellow": (255, 255, 0),
    "orange": (255, 165, 0),
    "purple": (128, 0, 128),
    "cyan": (0, 255, 255),
    "magenta": (255, 0, 255),
    "pink": (255, 192, 203),
    "brown": (139, 69, 19),
}


def parse_color(color_value: str | list | tuple) -> tuple[int, int, int]:
    """
    Parse a color value into an RGB tuple.

    Supports:
    - Color names: "red", "blue", etc.
    - Hex codes: "#FF0000", "FF0000"
    - RGB tuples/lists: [255, 0, 0], (255, 0, 0)

    Args:
        color_value: Color in any supported format

    Returns:
        RGB tuple (r, g, b)

    Raises:
        ValueError: If color format is invalid
    """
    # Handle tuple/list
    if isinstance(color_value, (list, tuple)):
        if len(color_value) != 3:
            raise ValueError(f"RGB color must have 3 values, got {len(color_value)}")
        r, g, b = color_value
        if not all(isinstance(v, int) and 0 <= v <= 255 for v in (r, g, b)):
            raise ValueError(f"RGB values must be integers between 0-255: {color_value}")
        return (r, g, b)

    # Handle string
    color_str = color_value.strip().lower()

    # Try color name
    if color_str in COLOR_NAMES:
        return COLOR_NAMES[color_str]

    # Try hex code
    hex_str = color_str.lstrip("#")
    if len(hex_str) == 6:
        try:
            r = int(hex_str[0:2], 16)
            g = int(hex_str[2:4], 16)
            b = int(hex_str[4:6], 16)
            return (r, g, b)
        except ValueError:
            pass

    raise ValueError(
        f"Invalid color '{color_value}'. Use color names ({', '.join(COLOR_NAMES.keys())}), "
        "hex codes (#FF0000), or RGB tuples ([255, 0, 0])"
    )


def get_timezone(timezone_str: str | None) -> ZoneInfo:
    """
    Get a ZoneInfo object for the given timezone string.

    Args:
        timezone_str: IANA timezone name (e.g., "America/New_York") or None for system timezone

    Returns:
        ZoneInfo object

    Raises:
        ValueError: If timezone is invalid
    """
    if timezone_str is None:
        # Use system local timezone - get the timezone name and create ZoneInfo
        local_tz = datetime.now().astimezone().tzinfo
        if local_tz is not None:
            tz_name = local_tz.tzname(None)
            if tz_name:
                try:
                    return ZoneInfo(tz_name)
                except ZoneInfoNotFoundError:
                    pass
        # Fallback to UTC if we can't determine local timezone
        return ZoneInfo("UTC")

    try:
        return ZoneInfo(timezone_str)
    except ZoneInfoNotFoundError:
        raise ValueError(
            f"Invalid timezone '{timezone_str}'. Use IANA timezone names like 'America/New_York'"
        )


def get_current_date(timezone: ZoneInfo | None = None) -> date:
    """Get the current date in the specified timezone."""
    if timezone is None:
        return date.today()
    return datetime.now(timezone).date()


def get_week_boundaries(target_date: date) -> tuple[date, date]:
    """
    Get the Monday-Sunday week boundaries for a given date.

    Args:
        target_date: The date to get week boundaries for

    Returns:
        Tuple of (monday, sunday) dates for the week containing target_date
    """
    # Monday is 0, Sunday is 6
    days_since_monday = target_date.weekday()
    monday = target_date.replace(day=target_date.day - days_since_monday)
    sunday = monday.replace(day=monday.day + 6)
    return (monday, sunday)


def is_date_in_current_week(check_date: date, today: date) -> bool:
    """Check if a date falls within the current week (Monday-Sunday)."""
    monday, sunday = get_week_boundaries(today)
    return monday <= check_date <= sunday


def expand_path(path_str: str) -> str:
    """Expand user home directory (~) in path strings."""
    from pathlib import Path
    return str(Path(path_str).expanduser())
