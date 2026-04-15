"""Tests for todo_background.utils module."""

import pytest
from datetime import date

from todo_background.utils import (
    parse_color,
    get_timezone,
    get_week_boundaries,
    is_date_in_current_week,
    expand_path,
    COLOR_NAMES,
)


class TestParseColor:
    """Tests for parse_color function."""

    def test_parse_color_name(self):
        """Test parsing color names."""
        assert parse_color("red") == (255, 0, 0)
        assert parse_color("blue") == (0, 0, 255)
        assert parse_color("white") == (255, 255, 255)
        assert parse_color("black") == (0, 0, 0)

    def test_parse_color_name_case_insensitive(self):
        """Test that color names are case insensitive."""
        assert parse_color("RED") == (255, 0, 0)
        assert parse_color("Red") == (255, 0, 0)
        assert parse_color("  red  ") == (255, 0, 0)

    def test_parse_color_hex_with_hash(self):
        """Test parsing hex colors with # prefix."""
        assert parse_color("#FF0000") == (255, 0, 0)
        assert parse_color("#00FF00") == (0, 255, 0)
        assert parse_color("#0000FF") == (0, 0, 255)
        assert parse_color("#FFFFFF") == (255, 255, 255)
        assert parse_color("#000000") == (0, 0, 0)

    def test_parse_color_hex_without_hash(self):
        """Test parsing hex colors without # prefix."""
        assert parse_color("FF0000") == (255, 0, 0)
        assert parse_color("00ff00") == (0, 255, 0)

    def test_parse_color_hex_case_insensitive(self):
        """Test that hex colors are case insensitive."""
        assert parse_color("#ff0000") == (255, 0, 0)
        assert parse_color("#FF0000") == (255, 0, 0)
        assert parse_color("#Ff0000") == (255, 0, 0)

    def test_parse_color_rgb_list(self):
        """Test parsing RGB as list."""
        assert parse_color([255, 0, 0]) == (255, 0, 0)
        assert parse_color([0, 255, 0]) == (0, 255, 0)
        assert parse_color([128, 128, 128]) == (128, 128, 128)

    def test_parse_color_rgb_tuple(self):
        """Test parsing RGB as tuple."""
        assert parse_color((255, 0, 0)) == (255, 0, 0)
        assert parse_color((0, 255, 0)) == (0, 255, 0)

    def test_parse_color_invalid_name(self):
        """Test that invalid color names raise ValueError."""
        with pytest.raises(ValueError, match="Invalid color"):
            parse_color("invalid_color")

    def test_parse_color_invalid_hex(self):
        """Test that invalid hex codes raise ValueError."""
        with pytest.raises(ValueError, match="Invalid color"):
            parse_color("#GG0000")
        with pytest.raises(ValueError, match="Invalid color"):
            parse_color("#FF00")  # Too short

    def test_parse_color_invalid_rgb_length(self):
        """Test that RGB with wrong length raises ValueError."""
        with pytest.raises(ValueError, match="3 values"):
            parse_color([255, 0])
        with pytest.raises(ValueError, match="3 values"):
            parse_color([255, 0, 0, 0])

    def test_parse_color_invalid_rgb_values(self):
        """Test that RGB with invalid values raises ValueError."""
        with pytest.raises(ValueError, match="0-255"):
            parse_color([256, 0, 0])
        with pytest.raises(ValueError, match="0-255"):
            parse_color([-1, 0, 0])

    def test_all_color_names_defined(self):
        """Test that all documented color names are parseable."""
        expected_colors = [
            "white", "black", "gray", "red", "green", "blue",
            "yellow", "orange", "purple", "cyan", "magenta", "pink", "brown"
        ]
        for color in expected_colors:
            assert color in COLOR_NAMES
            result = parse_color(color)
            assert isinstance(result, tuple)
            assert len(result) == 3


class TestGetTimezone:
    """Tests for get_timezone function."""

    def test_get_timezone_valid(self):
        """Test getting valid timezones."""
        from zoneinfo import ZoneInfo
        tz = get_timezone("America/New_York")
        assert isinstance(tz, ZoneInfo)

        tz = get_timezone("UTC")
        assert isinstance(tz, ZoneInfo)

        tz = get_timezone("Europe/London")
        assert isinstance(tz, ZoneInfo)

    def test_get_timezone_none_returns_zoneinfo(self):
        """Test that None returns a ZoneInfo object."""
        from zoneinfo import ZoneInfo
        tz = get_timezone(None)
        assert isinstance(tz, ZoneInfo)

    def test_get_timezone_invalid(self):
        """Test that invalid timezone raises ValueError."""
        with pytest.raises(ValueError, match="Invalid timezone"):
            get_timezone("Invalid/Timezone")

        with pytest.raises(ValueError, match="Invalid timezone"):
            get_timezone("Amercia/New_York")  # Typo


class TestWeekBoundaries:
    """Tests for week boundary functions."""

    def test_get_week_boundaries_monday(self):
        """Test week boundaries when date is Monday."""
        monday = date(2026, 4, 6)  # A Monday
        start, end = get_week_boundaries(monday)
        assert start == date(2026, 4, 6)
        assert end == date(2026, 4, 12)

    def test_get_week_boundaries_sunday(self):
        """Test week boundaries when date is Sunday."""
        sunday = date(2026, 4, 12)  # A Sunday
        start, end = get_week_boundaries(sunday)
        assert start == date(2026, 4, 6)
        assert end == date(2026, 4, 12)

    def test_get_week_boundaries_midweek(self):
        """Test week boundaries when date is mid-week."""
        wednesday = date(2026, 4, 8)  # A Wednesday
        start, end = get_week_boundaries(wednesday)
        assert start == date(2026, 4, 6)
        assert end == date(2026, 4, 12)

    def test_is_date_in_current_week_same_day(self):
        """Test that today is in current week."""
        today = date(2026, 4, 10)
        assert is_date_in_current_week(today, today) is True

    def test_is_date_in_current_week_same_week(self):
        """Test dates within the same week."""
        today = date(2026, 4, 10)  # Friday
        monday = date(2026, 4, 6)
        sunday = date(2026, 4, 12)
        assert is_date_in_current_week(monday, today) is True
        assert is_date_in_current_week(sunday, today) is True

    def test_is_date_in_current_week_different_week(self):
        """Test dates in different weeks."""
        today = date(2026, 4, 10)
        last_week = date(2026, 4, 5)  # Previous Sunday
        next_week = date(2026, 4, 13)  # Next Monday
        assert is_date_in_current_week(last_week, today) is False
        assert is_date_in_current_week(next_week, today) is False


class TestExpandPath:
    """Tests for expand_path function."""

    def test_expand_path_with_tilde(self):
        """Test that ~ is expanded."""
        import os
        result = expand_path("~/test.txt")
        assert result.startswith(os.path.expanduser("~"))
        assert result.endswith("test.txt")

    def test_expand_path_without_tilde(self):
        """Test absolute paths are unchanged."""
        result = expand_path("/absolute/path/file.txt")
        assert result == "/absolute/path/file.txt"

    def test_expand_path_relative(self):
        """Test relative paths."""
        result = expand_path("relative/path/file.txt")
        assert "relative/path/file.txt" in result
