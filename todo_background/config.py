"""
Configuration handling for todo_background.

Handles loading, validation, and default generation of TOML config files.
"""

import sys
import tomllib
from pathlib import Path

from todo_background.models import (
    Config,
    PriorityCategory,
    StatsConfig,
    SpecialBuckets,
)
from todo_background.utils import parse_color, expand_path


class ConfigValidationError(Exception):
    """Raised when config validation fails."""
    pass


def get_default_config_path() -> Path:
    """Get the default config file path based on the operating system."""
    if sys.platform == "win32":
        # Windows: %APPDATA%\todo-bg\config.toml
        appdata = Path.home() / "AppData" / "Roaming"
        return appdata / "todo-bg" / "config.toml"
    else:
        # Linux/macOS: ~/.config/todo-bg/config.toml
        return Path.home() / ".config" / "todo-bg" / "config.toml"


def get_default_config_content() -> str:
    """Generate the default config file content."""
    return '''# Todo Background Configuration

# Required paths
base_image = "~/wallpaper_base.png"
output_image = "~/wallpaper_output.png"
todo_file = "~/todo.txt"
done_file = "~/done.txt"

# Font settings
font_path = "DejaVu Sans"
font_size = 24

# Text position (percentage of image dimensions)
text_position_x = 5
text_position_y = 5

# Stats display options
show_project_stats = true
show_context_stats = true

# Priority categories (order determines importance, first = highest)
[priority_categories.high]
priorities = ["A"]
color = "red"

[priority_categories.medium]
priorities = ["B"]
color = "orange"

[priority_categories.low]
priorities = ["C"]
color = "yellow"
'''


def create_default_config(config_path: Path, verbose: bool = False, quiet: bool = False) -> None:
    """Create a default config file at the specified path."""
    # Create parent directories if needed
    config_dir = config_path.parent
    if not config_dir.exists():
        config_dir.mkdir(parents=True, exist_ok=True)
        if not quiet:
            print(f"Created config directory at '{config_dir}'")

    # Write default config
    config_path.write_text(get_default_config_content())
    if not quiet:
        print(f"Created default config file at '{config_path}'")


def load_config(config_path: Path, verbose: bool = False, quiet: bool = False) -> Config:
    """
    Load configuration from a TOML file.

    Args:
        config_path: Path to the config file
        verbose: Enable verbose logging
        quiet: Suppress non-error output

    Returns:
        Config object

    Raises:
        FileNotFoundError: If config file doesn't exist
        ConfigValidationError: If config is invalid
    """
    if not config_path.exists():
        raise FileNotFoundError(f"Config file not found: {config_path}")

    try:
        with open(config_path, "rb") as f:
            raw_config = tomllib.load(f)
    except tomllib.TOMLDecodeError as e:
        raise ConfigValidationError(f"Invalid TOML syntax: {e}")

    return parse_config(raw_config)


def parse_config(raw: dict) -> Config:
    """Parse raw config dict into a Config object."""
    errors = []

    # Required fields
    required_fields = [
        "base_image", "output_image", "todo_file", "done_file",
        "font_path", "font_size", "text_position_x", "text_position_y"
    ]

    for field_name in required_fields:
        if field_name not in raw:
            errors.append(f"Missing required field: {field_name}")

    if errors:
        raise ConfigValidationError("\n".join(errors))

    # Parse paths
    try:
        base_image = Path(expand_path(raw["base_image"]))
        output_image = Path(expand_path(raw["output_image"]))
        todo_file = Path(expand_path(raw["todo_file"]))
        done_file = Path(expand_path(raw["done_file"]))
    except Exception as e:
        raise ConfigValidationError(f"Invalid path: {e}")

    # Parse priority categories
    priority_categories = []
    raw_categories = raw.get("priority_categories", {})
    seen_priorities: dict[str, str] = {}  # priority -> category name

    for cat_name, cat_config in raw_categories.items():
        if not isinstance(cat_config, dict):
            errors.append(f"Invalid priority category '{cat_name}': must be a table")
            continue

        priorities = cat_config.get("priorities", [])
        if not isinstance(priorities, list):
            errors.append(f"Category '{cat_name}' priorities must be a list")
            continue

        # Check for duplicate priorities
        for p in priorities:
            if p in seen_priorities:
                errors.append(
                    f"Priority '{p}' is duplicated in categories '{seen_priorities[p]}' and '{cat_name}'"
                )
            seen_priorities[p] = cat_name

        # Parse color
        try:
            color = parse_color(cat_config.get("color", "white"))
        except ValueError as e:
            errors.append(f"Category '{cat_name}' color error: {e}")
            continue

        priority_categories.append(PriorityCategory(
            name=cat_name,
            priorities=priorities,
            color=color,
        ))

    # Parse stats config
    raw_stats = raw.get("stats", {})
    try:
        stats_text_color = parse_color(raw_stats.get("text_color", "white"))
        stats_border_color = parse_color(raw_stats.get("border_color", "white"))
    except ValueError as e:
        errors.append(f"Stats color error: {e}")
        stats_text_color = (255, 255, 255)
        stats_border_color = (255, 255, 255)

    stats_config = StatsConfig(text_color=stats_text_color, border_color=stats_border_color)

    # Parse special buckets
    raw_buckets = raw.get("special_buckets", {})
    try:
        other_color = parse_color(raw_buckets.get("other", {}).get("color", "white"))
        no_priority_color = parse_color(raw_buckets.get("no_priority", {}).get("color", "white"))
    except ValueError as e:
        errors.append(f"Special buckets color error: {e}")
        other_color = (255, 255, 255)
        no_priority_color = (255, 255, 255)

    special_buckets = SpecialBuckets(other_color=other_color, no_priority_color=no_priority_color)

    # Parse line number color
    try:
        line_number_color = parse_color(raw.get("line_number_color", "gray"))
    except ValueError as e:
        errors.append(f"Line number color error: {e}")
        line_number_color = (128, 128, 128)

    if errors:
        raise ConfigValidationError("\n".join(errors))

    return Config(
        base_image=base_image,
        output_image=output_image,
        todo_file=todo_file,
        done_file=done_file,
        font_path=raw["font_path"],
        font_size=raw["font_size"],
        text_position_x=raw["text_position_x"],
        text_position_y=raw["text_position_y"],
        timezone=raw.get("timezone"),
        max_todos=raw.get("max_todos"),
        show_line_numbers=raw.get("show_line_numbers", True),
        show_creation_date=raw.get("show_creation_date", True),
        show_priority_marker=raw.get("show_priority_marker", True),
        show_project_stats=raw.get("show_project_stats", True),
        show_context_stats=raw.get("show_context_stats", True),
        line_number_color=line_number_color,
        line_number_spacing=raw.get("line_number_spacing", 4),
        border_width=raw.get("border_width", 2),
        stats=stats_config,
        priority_categories=priority_categories,
        special_buckets=special_buckets,
    )


def validate_config(config: Config) -> None:
    """
    Perform additional validation on the config.

    Args:
        config: The parsed config object

    Raises:
        ConfigValidationError: If validation fails
    """
    errors = []

    # Validate timezone if specified
    if config.timezone:
        from todo_background.utils import get_timezone
        try:
            get_timezone(config.timezone)
        except ValueError as e:
            errors.append(str(e))

    # Validate position percentages
    if not (0 <= config.text_position_x <= 100):
        errors.append(f"text_position_x must be between 0 and 100, got {config.text_position_x}")
    if not (0 <= config.text_position_y <= 100):
        errors.append(f"text_position_y must be between 0 and 100, got {config.text_position_y}")

    # Validate font size
    if config.font_size <= 0:
        errors.append(f"font_size must be positive, got {config.font_size}")

    # Validate border width
    if config.border_width < 0:
        errors.append(f"border_width must be non-negative, got {config.border_width}")

    # Validate max_todos if specified
    if config.max_todos is not None and config.max_todos <= 0:
        errors.append(f"max_todos must be positive, got {config.max_todos}")

    # Check for priority gaps (warning only, not error)
    # This is logged but doesn't prevent execution

    if errors:
        raise ConfigValidationError("\n".join(errors))
