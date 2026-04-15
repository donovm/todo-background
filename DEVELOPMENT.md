# Development Guide

## Prerequisites

- Python 3.11 or higher
- `uv` package manager

## Setting Up Development Environment

### 1. Clone the Repository

```bash
git clone https://github.com/yourusername/todo_background.git
cd todo_background
```

### 2. Install uv

If you don't have `uv` installed:

```bash
# Linux/macOS
curl -LsSf https://astral.sh/uv/install.sh | sh

# Windows (PowerShell)
powershell -c "irm https://astral.sh/uv/install.ps1 | iex"
```

### 3. Create Virtual Environment and Install Dependencies

```bash
# Create venv and install dependencies
uv sync
```

## Running the Tool

During development, run the tool using:

```bash
uv run todo-bg
```

Or with arguments:

```bash
uv run todo-bg --help
uv run todo-bg --init
uv run todo-bg --dry-run
uv run todo-bg --verbose
```

## Project Structure

```
todo_background/
├── __init__.py          # Package initialization
├── __main__.py          # Entry point (python -m todo_background)
├── cli.py               # CLI argument parsing
├── config.py            # Config loading, validation, default generation
├── parser.py            # Todo.txt and done.txt parsing
├── stats.py             # Statistics calculation
├── renderer.py          # Image rendering
├── models.py            # Data classes/models (Todo, Stats, etc.)
└── utils.py             # Utilities (color parsing, timezone, etc.)
```

### Module Responsibilities

- **cli.py**: Argument parsing using argparse, flag validation
- **config.py**: TOML config loading/writing, validation, default generation
- **parser.py**: Parse todo.txt and done.txt file formats
- **stats.py**: Calculate statistics (completed today/week, priority counts)
- **renderer.py**: Image manipulation with Pillow, text rendering
- **models.py**: Data classes for Todo items, Stats, Config schema
- **utils.py**: Color parsing, timezone handling, common utilities

## Testing

### Manual Testing

Create test files:

```bash
# Create test todo.txt
cat > /tmp/test_todo.txt << EOF
(A) 2026-04-09 High priority task +project @context
(B) 2026-04-08 Medium priority task +work
(C) 2026-04-07 Low priority task
2026-04-06 No priority task
EOF

# Create test done.txt
cat > /tmp/test_done.txt << EOF
x 2026-04-10 2026-04-05 Completed task +project @context
x 2026-04-09 Another completed task
EOF

# Create test config
cat > /tmp/test_config.toml << EOF
base_image = "/path/to/test_base.png"
output_image = "/tmp/test_output.png"
todo_file = "/tmp/test_todo.txt"
done_file = "/tmp/test_done.txt"
font_path = "DejaVu Sans"
font_size = 24
text_position_x = 5
text_position_y = 5

[priority_categories.high]
priorities = ["A"]
color = "red"

[priority_categories.medium]
priorities = ["B"]
color = "orange"

[priority_categories.low]
priorities = ["C"]
color = "yellow"
EOF

# Run with test config
uv run todo-bg --config /tmp/test_config.toml --dry-run
```

## Code Style

- Follow PEP 8 guidelines
- Use type hints for function parameters and return values
- Add docstrings for modules, classes, and public functions
- Keep functions focused and single-purpose

## Exit Codes

When developing, ensure proper exit codes:

- `0` - Success
- `1` - Config error
- `2` - Input file error
- `3` - Output error
- `4` - Image processing error
- `5` - General/unexpected error

## Adding New Features

1. Update PRD.md with requirements
2. Implement in appropriate module
3. Update config.py if new config options needed
4. Update cli.py if new CLI flags needed
5. Test manually
6. Update documentation if needed

## Debugging

Enable verbose output for debugging:

```bash
uv run todo-bg --verbose
```

For dry-run with extra info:

```bash
uv run todo-bg --dry-run --verbose
```

## Dependencies

- **Runtime**: Pillow (external)
- **Built-in**: tomllib, zoneinfo, argparse, pathlib, sys, datetime

Add new dependencies sparingly - prefer built-in modules when possible.
