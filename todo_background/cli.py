"""
Command-line interface for todo-bg.

Handles argument parsing and main execution flow.
"""

import argparse
import sys
from pathlib import Path

from todo_background import __version__
from todo_background.config import (
    get_default_config_path,
    load_config,
    create_default_config,
    validate_config,
    ConfigValidationError,
)
from todo_background.parser import parse_todo_file, parse_done_file
from todo_background.stats import calculate_stats
from todo_background.renderer import render_image, render_dry_run
from todo_background.models import ExitCode


def parse_args(args: list[str] | None = None) -> argparse.Namespace:
    """Parse command-line arguments."""
    parser = argparse.ArgumentParser(
        prog="todo-bg",
        description="Automatically update desktop wallpaper images with todo.txt task lists and statistics.",
    )

    parser.add_argument(
        "-V", "--version",
        action="version",
        version=f"%(prog)s {__version__}",
    )

    parser.add_argument(
        "-c", "--config",
        type=Path,
        metavar="PATH",
        help="Custom config file path",
    )

    parser.add_argument(
        "-v", "--verbose",
        action="store_true",
        help="Verbose output (debug info, warnings, parsing details)",
    )

    parser.add_argument(
        "-q", "--quiet",
        action="store_true",
        help="Quiet mode (errors only)",
    )

    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Preview output without writing image",
    )

    parser.add_argument(
        "--init",
        action="store_true",
        help="Create default config file (prompts if exists)",
    )

    parser.add_argument(
        "--list-fonts",
        action="store_true",
        help="List available system fonts",
    )

    return parser.parse_args(args)


def print_error(message: str) -> None:
    """Print error message to stderr."""
    print(f"Error: {message}", file=sys.stderr)


def print_warning(message: str, quiet: bool = False) -> None:
    """Print warning message to stderr (unless quiet mode)."""
    if not quiet:
        print(f"Warning: {message}", file=sys.stderr)


def print_info(message: str, quiet: bool = False) -> None:
    """Print info message to stdout (unless quiet mode)."""
    if not quiet:
        print(message)


def print_verbose(message: str, verbose: bool = False) -> None:
    """Print verbose message to stdout (only in verbose mode)."""
    if verbose:
        print(message)


def run(args: argparse.Namespace) -> int:
    """Run the main application logic."""
    # Check for conflicting flags
    if args.dry_run and args.quiet:
        print_error("Cannot use --dry-run with --quiet mode")
        return ExitCode.CONFIG_ERROR

    # Handle --list-fonts flag
    if args.list_fonts:
        return handle_list_fonts()

    # Determine config path
    config_path = args.config if args.config else get_default_config_path()

    # Handle --init flag
    if args.init:
        return handle_init(config_path, args.quiet, args.verbose)

    # Load and validate config
    try:
        config = load_config(config_path, args.verbose, args.quiet)
        validate_config(config)
    except FileNotFoundError:
        print_error(f"Config file not found at '{config_path}'. Run 'todo-bg --init' to create one.")
        return ExitCode.CONFIG_ERROR
    except ConfigValidationError as e:
        print_error(f"Config validation error: {e}")
        return ExitCode.CONFIG_ERROR

    # Parse todo and done files
    todos = parse_todo_file(config, args.verbose, args.quiet)
    done_items = parse_done_file(config, args.verbose, args.quiet)

    # Calculate statistics
    stats = calculate_stats(todos, done_items, config)

    # Handle dry-run
    if args.dry_run:
        return handle_dry_run(todos, stats, config, args.verbose)

    # Render the image
    try:
        render_image(todos, stats, config, args.verbose, args.quiet)
    except FileNotFoundError as e:
        print_error(str(e))
        return ExitCode.INPUT_FILE_ERROR
    except IOError as e:
        print_error(str(e))
        return ExitCode.OUTPUT_ERROR
    except Exception as e:
        print_error(f"Image processing error: {e}")
        return ExitCode.IMAGE_ERROR

    return ExitCode.SUCCESS


def handle_init(config_path: Path, quiet: bool, verbose: bool) -> int:
    """Handle the --init flag to create default config."""
    if config_path.exists():
        # Prompt for confirmation
        try:
            response = input(f"Config file already exists at '{config_path}'. Overwrite? [y/N] ")
            if response.lower() not in ("y", "yes"):
                print_info("Config creation cancelled.", quiet)
                return ExitCode.SUCCESS
        except (EOFError, KeyboardInterrupt):
            print()
            return ExitCode.SUCCESS

    try:
        create_default_config(config_path, verbose, quiet)
        return ExitCode.SUCCESS
    except IOError as e:
        print_error(f"Failed to create config: {e}")
        return ExitCode.OUTPUT_ERROR


def handle_list_fonts() -> int:
    """List available system fonts."""
    from pathlib import Path

    font_dirs = [
        # Linux
        "/usr/share/fonts/truetype/dejavu",
        "/usr/share/fonts/truetype/msttcorefonts",
        "/usr/share/fonts/truetype/liberation",
        "/usr/share/fonts/truetype",
        "/usr/share/fonts/TTF",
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

    extensions = {'.ttf', '.otf', '.ttc'}
    fonts_found: dict[str, str] = {}

    print("Searching for fonts...")
    print()

    for font_dir in font_dirs:
        dir_path = Path(font_dir).expanduser()
        if not dir_path.exists():
            continue

        try:
            for file in dir_path.rglob("*"):
                if file.is_file() and file.suffix.lower() in extensions:
                    fonts_found[file.stem] = str(file)
        except PermissionError:
            continue

    if not fonts_found:
        print("No fonts found in system directories.")
        return ExitCode.SUCCESS

    print(f"Found {len(fonts_found)} fonts:\n")

    # Group by directory
    by_dir: dict[str, list[tuple[str, str]]] = {}
    for name, path in sorted(fonts_found.items()):
        dir_name = str(Path(path).parent)
        if dir_name not in by_dir:
            by_dir[dir_name] = []
        by_dir[dir_name].append((name, path))

    for dir_name, fonts in sorted(by_dir.items()):
        print(f"[{dir_name}]")
        for name, path in fonts[:10]:  # Limit to 10 per directory
            print(f"  {name}")
            print(f"    Path: {path}")
        if len(fonts) > 10:
            print(f"  ... and {len(fonts) - 10} more")
        print()

    print("To use a font, set font_path in your config to the full path, e.g.:")
    if fonts_found:
        example_path = next(iter(fonts_found.values()))
        print(f'  font_path = "{example_path}"')

    return ExitCode.SUCCESS


def handle_dry_run(todos: list, stats, config, verbose: bool) -> int:
    """Handle --dry-run flag to preview output."""
    output_lines = render_dry_run(todos, stats, config, verbose)
    for line in output_lines:
        print(line)

    # Show truncation info if applicable
    from todo_background.renderer import sort_todos
    sorted_todos = sort_todos(todos, config)

    # Estimate how many would fit (simplified calculation)
    if config.max_todos is not None and len(sorted_todos) > config.max_todos:
        truncated = len(sorted_todos) - config.max_todos
        print(f"\nTruncated {truncated} todos due to max_todos limit.")

    return ExitCode.SUCCESS
