"""
Parser for todo.txt and done.txt files.

Handles parsing of todo.txt format files according to the specification.
"""

import re
import sys
from datetime import date
from pathlib import Path

from todo_background.models import Todo, DoneItem, Config


# Regex patterns for parsing
PRIORITY_PATTERN = re.compile(r"^\(([A-Z])\)\s*")
DATE_PATTERN = re.compile(r"^(\d{4}-\d{2}-\d{2})\s*")
PROJECT_PATTERN = re.compile(r"\+(\S+)")
CONTEXT_PATTERN = re.compile(r"@(\S+)")
DONE_PATTERN = re.compile(r"^x\s+(\d{4}-\d{2}-\d{2})?\s*")
LINE_NUMBER_PATTERN = re.compile(r"^(\d+)\s+")


def parse_date(date_str: str) -> date | None:
    """Parse a date string in YYYY-MM-DD format."""
    try:
        return date.fromisoformat(date_str)
    except ValueError:
        return None


def parse_todo_line(line: str, line_number: int) -> Todo | None:
    """
    Parse a single todo line.

    Format: [line_num] [(priority)] [creation_date] description [+project] [@context]

    Args:
        line: The raw line from todo.txt
        line_number: The line number (1-indexed) from the file

    Returns:
        Todo object or None if line is invalid/empty
    """
    line = line.strip()
    if not line:
        return None

    original_line = line
    parsed_line_number = line_number

    # Extract line number if present at start (from `todo.sh ls` output)
    line_num_match = LINE_NUMBER_PATTERN.match(line)
    if line_num_match:
        parsed_line_number = int(line_num_match.group(1))
        line = line[line_num_match.end():]

    # Extract priority
    priority = None
    priority_match = PRIORITY_PATTERN.match(line)
    if priority_match:
        priority = priority_match.group(1)
        line = line[priority_match.end():]

    # Extract creation date
    creation_date = None
    date_match = DATE_PATTERN.match(line)
    if date_match:
        creation_date = parse_date(date_match.group(1))
        line = line[date_match.end():]

    # Extract projects and contexts
    projects = PROJECT_PATTERN.findall(line)
    contexts = CONTEXT_PATTERN.findall(line)

    # Remaining text is the description
    description = line.strip()

    if not description:
        return None

    return Todo(
        line_number=parsed_line_number,
        description=description,
        priority=priority,
        creation_date=creation_date,
        projects=projects,
        contexts=contexts,
        raw_text=original_line,
    )


def parse_done_line(line: str) -> DoneItem | None:
    """
    Parse a single done.txt line.

    Format: x [completion_date] [creation_date] description [+project] [@context]

    Args:
        line: The raw line from done.txt

    Returns:
        DoneItem object or None if line is invalid/empty
    """
    line = line.strip()
    if not line:
        return None

    original_line = line

    # Must start with 'x '
    done_match = DONE_PATTERN.match(line)
    if not done_match:
        return None

    completion_date = None
    if done_match.group(1):
        completion_date = parse_date(done_match.group(1))

    line = line[done_match.end():]

    # Extract priority (might be present after completion)
    priority = None
    priority_match = PRIORITY_PATTERN.match(line)
    if priority_match:
        priority = priority_match.group(1)
        line = line[priority_match.end():]

    # Extract creation date
    creation_date = None
    date_match = DATE_PATTERN.match(line)
    if date_match:
        creation_date = parse_date(date_match.group(1))
        line = line[date_match.end():]

    # Extract projects and contexts
    projects = PROJECT_PATTERN.findall(line)
    contexts = CONTEXT_PATTERN.findall(line)

    # Remaining text is the description
    description = line.strip()

    return DoneItem(
        description=description,
        completion_date=completion_date,
        creation_date=creation_date,
        priority=priority,
        projects=projects,
        contexts=contexts,
        raw_text=original_line,
    )


def parse_todo_file(config: Config, verbose: bool = False, quiet: bool = False) -> list[Todo]:
    """
    Parse the todo.txt file.

    Args:
        config: Application config with file paths
        verbose: Enable verbose logging
        quiet: Suppress non-error output

    Returns:
        List of Todo objects
    """
    return _parse_file(
        config.todo_file,
        parse_todo_line,
        "todo.txt",
        verbose,
        quiet,
    )


def parse_done_file(config: Config, verbose: bool = False, quiet: bool = False) -> list[DoneItem]:
    """
    Parse the done.txt file.

    Args:
        config: Application config with file paths
        verbose: Enable verbose logging
        quiet: Suppress non-error output

    Returns:
        List of DoneItem objects
    """
    return _parse_file(
        config.done_file,
        parse_done_line,
        "done.txt",
        verbose,
        quiet,
    )


def _parse_file(
    file_path: Path,
    parse_func,
    file_type: str,
    verbose: bool,
    quiet: bool,
) -> list:
    """
    Generic file parsing function.

    Args:
        file_path: Path to the file
        parse_func: Function to parse each line
        file_type: Description of file type for error messages
        verbose: Enable verbose logging
        quiet: Suppress non-error output

    Returns:
        List of parsed items
    """
    items = []
    skipped_count = 0

    if not file_path.exists():
        print(f"Error: {file_type} file not found at '{file_path}'", file=sys.stderr)
        return items

    try:
        with open(file_path, "r", encoding="utf-8") as f:
            for line_num, line in enumerate(f, start=1):
                try:
                    # For todo lines, pass line number
                    if file_type == "todo.txt":
                        item = parse_func(line, line_num)
                    else:
                        item = parse_func(line)

                    if item is not None:
                        items.append(item)
                    elif line.strip():  # Non-empty line that failed to parse
                        skipped_count += 1
                        if verbose:
                            print(f"Warning: Skipped malformed line {line_num} in {file_type}: {line.strip()}")
                except Exception as e:
                    skipped_count += 1
                    if verbose:
                        print(f"Warning: Error parsing line {line_num} in {file_type}: {e}")

    except IOError as e:
        print(f"Error: Failed to read {file_type}: {e}", file=sys.stderr)
        return items

    if skipped_count > 0 and verbose:
        print(f"Skipped {skipped_count} malformed lines in {file_type}")

    if verbose:
        print(f"Parsed {len(items)} items from {file_type}")

    return items
