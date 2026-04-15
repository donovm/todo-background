"""
Image rendering for todo_background.

Handles rendering text, statistics, and todos onto images using Pillow.
"""

import math
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from PIL.ImageFont import FreeTypeFont

from todo_background.models import Todo, Stats, Config
from todo_background.stats import format_stats_lines


def get_font(font_path: str, font_size: int) -> FreeTypeFont | ImageFont.ImageFont:
    """
    Load a font, falling back to default if not found.

    Supports two modes:
    1. Absolute path: "/path/to/font.ttf" - loads the specific file
    2. Font name: "Arial" - searches system font directories for first match

    Args:
        font_path: Path to font file or font name (e.g., "Arial", "DejaVu Sans")
        font_size: Font size in pixels

    Returns:
        ImageFont object
    """
    # Mode 1: Absolute/relative path - try it directly
    if font_path.endswith(('.ttf', '.otf', '.ttc')) or '/' in font_path or '\\' in font_path:
        try:
            expanded_path = str(Path(font_path).expanduser())
            return ImageFont.truetype(expanded_path, font_size)
        except OSError as e:
            print(f"Error: Could not load font from path '{font_path}': {e}", file=sys.stderr)
            # Fall through to search mode

    # Mode 2: Font name - search system directories
    # Try the font name directly first (works if system has fontconfig)
    try:
        return ImageFont.truetype(font_path, font_size)
    except OSError:
        pass

    # Search system font directories
    found_font = _search_font_by_name(font_path)
    if found_font:
        try:
            return ImageFont.truetype(str(found_font), font_size)
        except OSError:
            pass

    # Fall back to default
    print(f"Error: Font '{font_path}' not found, using default font", file=sys.stderr)
    print(f"  Tip: Use --list-fonts to see available fonts", file=sys.stderr)
    print(f"  Tip: Use a full path like '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'", file=sys.stderr)
    return ImageFont.load_default()


def _search_font_by_name(font_name: str) -> Path | None:
    """
    Search for a font by name in system font directories.

    Searches for the first matching font file. For example, "Arial" will match
    "/path/to/Arial.ttf", "Arial-Regular.ttf", etc.

    Args:
        font_name: Font name to search for (e.g., "Arial", "DejaVu Sans")

    Returns:
        Path to font file if found, None otherwise
    """
    # Common system font directories
    font_dirs = [
        # Linux
        "/usr/share/fonts/truetype/dejavu",
        "/usr/share/fonts/truetype/msttcorefonts",
        "/usr/share/fonts/truetype/liberation",
        "/usr/share/fonts/truetype",
        "/usr/share/fonts/TTF",
        "/usr/share/fonts",
        "/usr/local/share/fonts",
        "~/.fonts",
        "~/.local/share/fonts",
        # Windows
        "C:/Windows/Fonts",
        # macOS
        "/System/Library/Fonts",
        "/Library/Fonts",
        "~/Library/Fonts",
    ]

    # Build list of possible font file names to match
    # "DejaVu Sans" -> ["DejaVu Sans", "DejaVuSans", "dejavusans", "DejaVu-Sans", etc.]
    font_name_no_spaces = font_name.replace(' ', '')
    font_name_hyphen = font_name.replace(' ', '-')

    search_terms = [
        font_name.lower(),
        font_name_no_spaces.lower(),
        font_name_hyphen.lower(),
    ]

    extensions = {'.ttf', '.otf', '.ttc'}

    # Search directories
    for font_dir in font_dirs:
        dir_path = Path(font_dir).expanduser()
        if not dir_path.exists():
            continue

        try:
            # Recursively search directory
            for file in dir_path.rglob("*"):
                if not file.is_file():
                    continue

                if file.suffix.lower() not in extensions:
                    continue

                # Check if any search term matches the file stem
                file_stem_lower = file.stem.lower()
                for term in search_terms:
                    if term in file_stem_lower or file_stem_lower.startswith(term):
                        return file

        except PermissionError:
            continue

    return None


def calculate_text_position(image_width: int, image_height: int, x_percent: float, y_percent: float) -> tuple[int, int]:
    """Calculate pixel position from percentage values."""
    x = math.floor(image_width * x_percent / 100)
    y = math.floor(image_height * y_percent / 100)
    return (x, y)


def calculate_max_width(image_width: int, start_x: int, padding_percent: float = 5.0) -> int:
    """Calculate maximum text width based on image dimensions."""
    right_padding = math.floor(image_width * padding_percent / 100)
    return image_width - start_x - right_padding


def wrap_text(
    text: str,
    font: FreeTypeFont | ImageFont.ImageFont,
    max_width: int,
    draw: ImageDraw.ImageDraw,
    max_lines: int = 2,
) -> list[str]:
    """
    Wrap text to fit within max_width, returning up to max_lines.

    Args:
        text: Text to wrap
        font: Font to use for measuring
        max_width: Maximum width in pixels
        draw: ImageDraw object for text measurement
        max_lines: Maximum number of lines to return

    Returns:
        List of text lines (1-2 lines)
    """
    # Check if text fits on one line
    if draw.textlength(text, font=font) <= max_width:
        return [text]

    # Need to wrap - split by words
    words = text.split()
    lines = []
    current_line = []
    remaining_words = []

    for i, word in enumerate(words):
        # Try adding this word to current line
        test_line = " ".join(current_line + [word])

        if draw.textlength(test_line, font=font) <= max_width:
            current_line.append(word)
        else:
            # Word doesn't fit - finish current line
            if current_line:
                lines.append(" ".join(current_line))
                current_line = [word]

                # Check if we've reached max lines
                if len(lines) >= max_lines:
                    # Save remaining words for truncation check
                    remaining_words = words[i:]
                    break
            else:
                # Single word is too long for the line - truncate it
                current_line = [word]
                remaining_words = words[i+1:]
                break

    # Add any remaining text if we haven't hit max lines
    if current_line and len(lines) < max_lines:
        lines.append(" ".join(current_line))
        remaining_words = []

    # Only add ellipsis if there are remaining words that were truncated
    if remaining_words:
        # There's more text that was cut off - add ellipsis to last line
        last_line = lines[-1]
        ellipsis = "..."

        # Binary search for truncation point to fit ellipsis
        low, high = 0, len(last_line)
        while low < high:
            mid = (low + high + 1) // 2
            test_text = last_line[:mid] + ellipsis
            if draw.textlength(test_text, font=font) <= max_width:
                low = mid
            else:
                high = mid - 1

        lines[-1] = last_line[:low] + ellipsis

    return lines


def truncate_text(
    text: str,
    font: FreeTypeFont | ImageFont.ImageFont,
    max_width: int,
    draw: ImageDraw.ImageDraw,
) -> str:
    """Truncate text with ellipsis if it exceeds max width."""
    if draw.textlength(text, font=font) <= max_width:
        return text

    ellipsis = "..."

    # Binary search for the right length
    low, high = 0, len(text)
    while low < high:
        mid = (low + high + 1) // 2
        if draw.textlength(text[:mid] + ellipsis, font=font) <= max_width:
            low = mid
        else:
            high = mid - 1

    return text[:low] + ellipsis


def sort_todos(todos: list[Todo], config: Config) -> list[Todo]:
    """
    Sort todos by priority category importance, then by date.

    Args:
        todos: List of todos to sort
        config: Application configuration

    Returns:
        Sorted list of todos
    """
    def get_category_index(todo: Todo) -> int:
        """Get the index of the todo's category (lower = higher priority)."""
        if todo.priority is None:
            return len(config.priority_categories) + 1  # After "other"

        for i, category in enumerate(config.priority_categories):
            if todo.priority in category.priorities:
                return i

        return len(config.priority_categories)  # "other" category

    def sort_key(todo: Todo):
        category_index = get_category_index(todo)
        # Items without dates come first (None sorts before any date)
        # Then sort by date (oldest first)
        has_date = 0 if todo.creation_date is None else 1
        return (category_index, has_date, todo.creation_date or "")

    return sorted(todos, key=sort_key)


def format_todo_line(
    todo: Todo,
    max_line_number_width: int,
    config: Config,
) -> str:
    """Format a todo item for display."""
    parts = []

    # Line number with fixed width alignment
    if config.show_line_numbers:
        line_num_str = str(todo.line_number).rjust(max_line_number_width)
        spacing = " " * config.line_number_spacing
        parts.append(f"{line_num_str}{spacing}")

    # Priority marker
    if config.show_priority_marker and todo.priority:
        parts.append(f"({todo.priority}) ")

    # Creation date
    if config.show_creation_date and todo.creation_date:
        parts.append(f"{todo.creation_date.isoformat()} ")

    # Description (includes +projects and @contexts)
    parts.append(todo.description)

    return "".join(parts)


def render_image(
    todos: list[Todo],
    stats: Stats,
    config: Config,
    verbose: bool = False,
    quiet: bool = False,
) -> None:
    """
    Render todos and stats onto the base image and save.

    Args:
        todos: List of todo items to render
        stats: Statistics to display
        config: Application configuration
        verbose: Enable verbose logging
        quiet: Suppress non-error output

    Raises:
        FileNotFoundError: If base image doesn't exist
        IOError: If output directory doesn't exist or write fails
    """
    # Validate paths
    if not config.base_image.exists():
        raise FileNotFoundError(f"Base image not found at '{config.base_image}'")

    if not config.output_image.parent.exists():
        raise IOError(f"Output directory does not exist: '{config.output_image.parent}'")

    # Load base image
    try:
        image = Image.open(config.base_image)
        original_format = image.format
    except Exception as e:
        raise IOError(f"Failed to open base image: {e}")

    draw = ImageDraw.Draw(image)
    font = get_font(config.font_path, config.font_size)

    # Calculate positions
    image_width, image_height = image.size
    start_x, start_y = calculate_text_position(
        image_width, image_height,
        config.text_position_x, config.text_position_y
    )
    max_width = calculate_max_width(image_width, start_x)

    # Calculate line height
    line_height = int(config.font_size * 1.2)
    section_spacing = config.font_size * 2

    current_y = start_y

    # Calculate stats box dimensions
    padding = int(config.font_size * 0.5)
    # Stats box has padding on sides, so reduce max width for text
    stats_box_max_width = max_width - (2 * padding)

    # Render stats box with proper width constraint
    stats_lines = format_stats_lines(stats, config, font, draw, stats_box_max_width)
    stats_height = len(stats_lines) * line_height

    # Draw stats box border
    box_coords = [
        start_x - padding,
        start_y - padding,
        start_x + max_width + padding,
        start_y + stats_height + padding,
    ]
    draw.rectangle(box_coords, outline=config.stats.border_color, width=config.border_width)

    # Draw stats text (left-justified)
    for line in stats_lines:
        draw.text((start_x, current_y), line, font=font, fill=config.stats.text_color)
        current_y += line_height

    # Move past stats box and add spacing
    current_y = start_y + stats_height + padding + section_spacing

    # Sort todos
    sorted_todos = sort_todos(todos, config)

    # Calculate available space for todos
    available_height = image_height - current_y - padding
    max_todo_lines = int(available_height / line_height)

    # Apply max_todos limit if configured
    if config.max_todos is not None:
        max_todo_lines = min(max_todo_lines, config.max_todos)

    # Get max line number width for alignment
    if sorted_todos and config.show_line_numbers:
        max_line_number = max(t.line_number for t in sorted_todos)
        max_line_number_width = len(str(max_line_number))
    else:
        max_line_number_width = 0

    # Render todos (accounting for wrapping to 2 lines)
    todos_to_display = []
    lines_used = 0

    for todo in sorted_todos:
        # Each todo can take up to 2 lines, so check if we have space
        if lines_used >= max_todo_lines:
            break

        # Reserve space for this todo (up to 2 lines)
        # We'll determine actual lines needed when rendering
        todos_to_display.append(todo)
        lines_used += 2  # Pessimistic: assume each todo takes 2 lines

    truncated_count = len(sorted_todos) - len(todos_to_display)

    for todo in todos_to_display:
        # Check if we still have space
        remaining_space = image_height - current_y - padding
        if remaining_space < line_height:
            truncated_count += 1
            continue

        # Format the line
        line_text = format_todo_line(todo, max_line_number_width, config)

        # Get color based on priority
        color = config.get_priority_color(todo.priority)

        # Handle line number coloring separately
        if config.show_line_numbers:
            line_num_str = str(todo.line_number).rjust(max_line_number_width)
            spacing = " " * config.line_number_spacing
            line_num_part = f"{line_num_str}{spacing}"

            # Calculate offset for rest of text
            line_num_width = draw.textlength(line_num_part, font=font)
            text_x = start_x + line_num_width

            # Get remaining text (without line number)
            remaining_text = line_text[len(line_num_part):]
            remaining_max_width = max_width - int(line_num_width)

            # Wrap text to up to 2 lines
            wrapped_lines = wrap_text(remaining_text, font, remaining_max_width, draw, max_lines=2)

            # Draw each line
            for i, text_line in enumerate(wrapped_lines):
                # Draw line number only on first line
                if i == 0:
                    draw.text((start_x, current_y), line_num_part, font=font, fill=config.line_number_color)
                else:
                    # Indent continuation line to align with text (not line number)
                    pass

                # Draw text in priority color
                draw.text((text_x, current_y), text_line, font=font, fill=color)
                current_y += line_height
        else:
            # Wrap text to up to 2 lines
            wrapped_lines = wrap_text(line_text, font, max_width, draw, max_lines=2)

            # Draw each line
            for text_line in wrapped_lines:
                draw.text((start_x, current_y), text_line, font=font, fill=color)
                current_y += line_height

    # Log truncation info
    if truncated_count > 0 and verbose:
        print(f"Truncated {truncated_count} todos due to space constraints")

    # Save the image
    try:
        # Determine format from original or output extension
        save_format = original_format
        if save_format is None:
            ext = config.output_image.suffix.lower()
            format_map = {
                ".png": "PNG",
                ".jpg": "JPEG",
                ".jpeg": "JPEG",
                ".bmp": "BMP",
                ".gif": "GIF",
            }
            save_format = format_map.get(ext, "PNG")

        image.save(config.output_image, format=save_format)

        if verbose:
            print(f"Saved image to '{config.output_image}'")
    except Exception as e:
        raise IOError(f"Failed to save image: {e}")


def render_dry_run(
    todos: list[Todo],
    stats: Stats,
    config: Config,
    verbose: bool = False,
) -> list[str]:
    """
    Generate dry-run preview output.

    Args:
        todos: List of todo items
        stats: Statistics
        config: Application configuration
        verbose: Enable verbose output

    Returns:
        List of lines to display
    """
    output_lines = []

    if verbose:
        output_lines.append(f"Config file: {config.base_image.parent}")
        output_lines.append(f"Base image: {config.base_image}")
        output_lines.append(f"Todo file: {config.todo_file} ({len(todos)} items)")
        output_lines.append(f"Font: {config.font_path} @ {config.font_size}px")
        output_lines.append("")

    # Stats lines
    stats_lines = format_stats_lines(stats, config)
    output_lines.extend(stats_lines)
    output_lines.append("")

    # Sort todos
    sorted_todos = sort_todos(todos, config)

    # Get max line number width
    if sorted_todos and config.show_line_numbers:
        max_line_number = max(t.line_number for t in sorted_todos)
        max_line_number_width = len(str(max_line_number))
    else:
        max_line_number_width = 0

    # Format todos
    for todo in sorted_todos:
        line_text = format_todo_line(todo, max_line_number_width, config)
        output_lines.append(line_text)

    return output_lines
