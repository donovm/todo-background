# Todo Background Updater

Automatically update desktop wallpaper images with todo.txt task lists and statistics.

## Overview

Todo Background Updater reads your todo.txt and done.txt files, then renders incomplete tasks and summary statistics onto a base image. The resulting image can be set as your desktop wallpaper, giving you a persistent view of your tasks.

## Features

- ✅ Display incomplete todos from todo.txt format files
- ✅ Summary statistics (completed today/this week, remaining tasks, priority counts)
- ✅ Priority-based color coding (fully configurable categories)
- ✅ Automatic space management and truncation
- ✅ Cross-platform support (Linux, Windows, macOS)
- ✅ Minimal dependencies (Pillow only)
- ✅ TOML configuration with sensible defaults

## Quick Start

See [INSTALL.md](INSTALL.md) for installation instructions.

See [DEVELOPMENT.md](DEVELOPMENT.md) for development setup.

## Usage

```bash
# Run with default config
todo-bg

# Use custom config
todo-bg --config /path/to/config.toml

# Preview without writing output
todo-bg --dry-run

# Verbose mode for debugging
todo-bg --verbose

# Initialize config file
todo-bg --init
```

## Configuration

Configuration is stored in TOML format:
- **Linux/macOS**: `~/.config/todo-bg/config.toml`
- **Windows**: `%APPDATA%\todo-bg\config.toml`

Run `todo-bg --init` to create a default configuration file.

### Minimal Configuration Example

```toml
base_image = "~/wallpaper_base.png"
output_image = "~/wallpaper_output.png"
todo_file = "~/todo.txt"
done_file = "~/done.txt"
font_path = "DejaVu Sans"
font_size = 24
text_position_x = 5  # percentage
text_position_y = 5  # percentage

[priority_categories.high]
priorities = ["A"]
color = "red"

[priority_categories.medium]
priorities = ["B"]
color = "orange"

[priority_categories.low]
priorities = ["C"]
color = "yellow"
```

For a complete configuration reference, see the [PRD.md](PRD.md) documentation.

## Todo.txt Format

This tool reads standard [todo.txt format](http://todotxt.org/) files:

**todo.txt example:**
```
(A) 2026-04-09 Important task +project @context
(B) 2026-04-08 Medium priority task
2026-04-07 No priority task
```

**done.txt example:**
```
x 2026-04-10 2026-04-05 Completed task +project @context
x 2026-04-09 Another completed task
```

## Scheduling

To automatically update your wallpaper, set up a scheduled task:

**Linux/macOS (cron):**
```bash
# Update every 5 minutes
*/5 * * * * /path/to/todo-bg
```

**Windows (Task Scheduler):**
Create a task that runs `todo-bg` at your desired interval.

## Requirements

- Python 3.11 or higher
- Pillow (automatically installed)

## License

MIT License - see [LICENSE](LICENSE) file for details.

## Documentation

- [Installation Guide](INSTALL.md)
- [Development Guide](DEVELOPMENT.md)
- [Product Requirements Document](PRD.md)
