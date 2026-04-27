"""
Statistics calculation for todo_background.

Calculates completion stats, priority counts, and other metrics.
"""

from todo_background.models import Todo, DoneItem, Stats, Config, ProjectContextStats
from todo_background.utils import get_timezone, get_current_date, is_date_in_current_week


def calculate_stats(
    todos: list[Todo],
    done_items: list[DoneItem],
    config: Config,
    timestamp: str | None = None,
) -> Stats:
    """
    Calculate statistics from todo and done items.

    Args:
        todos: List of incomplete todo items
        done_items: List of completed items
        config: Application configuration
        timestamp: ISO format timestamp (YYYY-MM-DDTHH:MM). If None, uses current time.

    Returns:
        Stats object with calculated values
    """
    # Generate timestamp if not provided
    if timestamp is None:
        from datetime import datetime

        # Use configured timezone if provided, otherwise use system local time
        if config.timezone:
            tz = get_timezone(config.timezone)
            now = datetime.now(tz)
        else:
            # Use system local timezone
            now = datetime.now().astimezone()

        # Format as: YYYY-MM-DD HH:MM AM/PM Timezone
        # Example: 2026-04-14 03:30 PM CDT
        date_str = now.strftime("%Y-%m-%d")
        time_str = now.strftime("%I:%M %p")  # HH:MM AM/PM
        tz_name = now.strftime("%Z")  # Timezone abbreviation

        # If %Z returns empty (shouldn't happen), fallback to configured timezone name
        if not tz_name and config.timezone:
            tz_name = config.timezone

        timestamp = f"{date_str} {time_str} {tz_name}"
    # Get current date in configured timezone
    timezone = get_timezone(config.timezone)
    today = get_current_date(timezone)

    # Calculate completion stats
    completed_today = 0
    completed_this_week = 0
    items_missing_dates = 0

    for item in done_items:
        if item.completion_date is None:
            items_missing_dates += 1
            continue

        if item.completion_date == today:
            completed_today += 1

        if is_date_in_current_week(item.completion_date, today):
            completed_this_week += 1

    # Calculate priority category counts
    category_counts: dict[str, int] = {}
    other_count = 0
    no_priority_count = 0

    # Initialize category counts in config order
    for category in config.priority_categories:
        category_counts[category.name] = 0

    for todo in todos:
        if todo.priority is None:
            no_priority_count += 1
        else:
            category = config.get_priority_category(todo.priority)
            if category:
                category_counts[category.name] += 1
            else:
                other_count += 1

    # Calculate project and context stats (only from todos, not from done items only)
    project_stats = calculate_project_context_stats(todos, done_items, is_project=True, only_from_todos=True)
    context_stats = calculate_project_context_stats(todos, done_items, is_project=False, only_from_todos=True)

    return Stats(
        completed_today=completed_today,
        completed_this_week=completed_this_week,
        remaining_incomplete=len(todos),
        category_counts=category_counts,
        other_count=other_count,
        no_priority_count=no_priority_count,
        project_stats=project_stats,
        context_stats=context_stats,
        timestamp=timestamp,
    )


def calculate_project_context_stats(
    todos: list[Todo],
    done_items: list[DoneItem],
    is_project: bool,
    only_from_todos: bool = True,
) -> list[ProjectContextStats]:
    """
    Calculate statistics for projects or contexts.

    Args:
        todos: List of incomplete todo items
        done_items: List of completed items
        is_project: True for projects (+tag), False for contexts (@tag)
        only_from_todos: If True, only include tags found in todos (not just in done_items)

    Returns:
        List of ProjectContextStats sorted by name
    """
    # Collect all tags and their counts
    tag_completed: dict[str, int] = {}
    tag_incomplete: dict[str, int] = {}
    tags_in_todos: set[str] = set()

    # Count incomplete items (from todos)
    for todo in todos:
        tags = todo.projects if is_project else todo.contexts
        for tag in tags:
            tag_incomplete[tag] = tag_incomplete.get(tag, 0) + 1
            tags_in_todos.add(tag)

    # Count completed items (from done_items)
    for done in done_items:
        tags = done.projects if is_project else done.contexts
        for tag in tags:
            tag_completed[tag] = tag_completed.get(tag, 0) + 1

    # Determine which tags to include
    if only_from_todos:
        # Only include tags that appear in incomplete todos
        all_tags = tags_in_todos
    else:
        # Include all tags from both todos and done items
        all_tags = set(tag_completed.keys()) | set(tag_incomplete.keys())

    # Build stats list
    stats_list = []
    for tag in all_tags:
        completed = tag_completed.get(tag, 0)
        incomplete = tag_incomplete.get(tag, 0)
        total = completed + incomplete
        stats_list.append(ProjectContextStats(
            name=tag,
            completed=completed,
            total=total,
        ))

    # Sort by name
    stats_list.sort(key=lambda s: s.name.lower())

    return stats_list


def format_stats_lines(
    stats: Stats,
    config: Config,
    font=None,
    draw=None,
    max_width_pixels: int | None = None
) -> list[str]:
    """
    Format statistics into display lines.

    Args:
        stats: Calculated statistics
        config: Application configuration
        font: PIL font object (optional, used for measuring text width)
        draw: PIL ImageDraw object (optional, used for measuring text width)
        max_width_pixels: Maximum width in pixels. If None, no wrapping constraint.

    Returns:
        List of formatted lines for display
    """
    lines = []

    # Line 1: Timestamp + Time-based stats
    line1_parts = [
        f"Completed Today: {stats.completed_today}",
        f"This Week: {stats.completed_this_week}",
    ]
    line1_main = " | ".join(line1_parts)

    # Add timestamp on the left side
    if stats.timestamp:
        line1 = f"{stats.timestamp}  {line1_main}"
    else:
        line1 = line1_main

    lines.append(line1)

    # Line 2: Remaining + category counts
    line2_parts = [f"Remaining: {stats.remaining_incomplete}"]

    # Add category counts (only non-zero categories, in config order)
    for category in config.priority_categories:
        count = stats.category_counts.get(category.name, 0)
        if count > 0:
            # Capitalize first letter of category name
            display_name = category.name.capitalize()
            line2_parts.append(f"{display_name}: {count}")

    lines.append(" | ".join(line2_parts))

    # Line 3 (if needed): Other and No Priority
    line3_parts = []

    if stats.other_count > 0:
        line3_parts.append(f"Other: {stats.other_count}")

    if stats.no_priority_count > 0:
        line3_parts.append(f"No Priority: {stats.no_priority_count}")

    if line3_parts:
        lines.append(" | ".join(line3_parts))

    # Project stats (if enabled and any projects exist)
    if config.show_project_stats and stats.project_stats:
        project_parts = []
        for ps in stats.project_stats:
            project_parts.append(f"+{ps.name}: {ps.completed}/{ps.total} ({ps.percent_complete:.0f}%)")

        # Wrap to max 2 lines if needed
        if font and draw and max_width_pixels:
            project_lines = _wrap_stats_to_lines(project_parts, "Projects: ", max_lines=2, font=font, draw=draw, max_width=max_width_pixels)
        else:
            project_lines = _wrap_stats_to_lines(project_parts, "Projects: ", max_lines=2)
        lines.extend(project_lines)

    # Context stats (if enabled and any contexts exist)
    if config.show_context_stats and stats.context_stats:
        context_parts = []
        for cs in stats.context_stats:
            context_parts.append(f"@{cs.name}: {cs.completed}/{cs.total} ({cs.percent_complete:.0f}%)")

        # Wrap to max 2 lines if needed
        if font and draw and max_width_pixels:
            context_lines = _wrap_stats_to_lines(context_parts, "Contexts: ", max_lines=2, font=font, draw=draw, max_width=max_width_pixels)
        else:
            context_lines = _wrap_stats_to_lines(context_parts, "Contexts: ", max_lines=2)
        lines.extend(context_lines)

    return lines


def _wrap_stats_to_lines(
    parts: list[str],
    prefix: str,
    max_lines: int = 2,
    font=None,
    draw=None,
    max_width: int | None = None,
) -> list[str]:
    """
    Wrap stat parts into multiple lines with a prefix on the first line.

    Args:
        parts: List of stat parts to display (e.g., ["+proj1: 1/2 (50%)", "+proj2: 3/4 (75%)"])
        prefix: Prefix for first line (e.g., "Projects: ")
        max_lines: Maximum number of lines to use
        font: PIL font object (optional, for measuring text width)
        draw: PIL ImageDraw object (optional, for measuring text width)
        max_width: Maximum width in pixels (optional, for measuring text width)

    Returns:
        List of formatted lines
    """
    if not parts:
        return []

    lines = []
    current_line_parts = []

    for i, part in enumerate(parts):
        current_line_parts.append(part)

        # Check if we should start a new line
        is_last_part = (i == len(parts) - 1)
        current_line_num = len(lines) + 1

        # Determine if we need to wrap
        should_wrap = False
        if not is_last_part and current_line_num < max_lines:
            if font and draw and max_width:
                # Measure actual text width
                test_line = " | ".join(current_line_parts)
                if current_line_num == 1:
                    test_text = prefix + test_line
                else:
                    test_text = "  " + test_line

                text_width = draw.textlength(test_text, font=font)
                should_wrap = text_width > max_width
            else:
                # Fallback to simple heuristic: wrap every 3-4 items
                should_wrap = len(current_line_parts) >= 3

        if should_wrap:
            # Add current line
            if lines:
                # Continuation line - indent with spaces
                lines.append("  " + " | ".join(current_line_parts))
            else:
                # First line - use prefix
                lines.append(prefix + " | ".join(current_line_parts))
            current_line_parts = []

    # Add remaining parts
    if current_line_parts:
        if lines:
            # Continuation line
            lines.append("  " + " | ".join(current_line_parts))
        else:
            # First line
            lines.append(prefix + " | ".join(current_line_parts))

    return lines
