# Product Requirements Document (PRD)
## Todo Background Updater

**Version:** 0.1.0  
**Date:** 2026-04-10  
**Status:** MVP Definition

---

## 1. Project Overview

### 1.1 Project Name
Todo Background Updater (`todo_background`)

### 1.2 Purpose
Automatically update a desktop wallpaper image with todo items from todo.txt format files, displaying incomplete tasks and summary statistics. The updated image can be set as a desktop background and refreshed on a schedule (via cron/Task Scheduler).

### 1.3 Problem Statement
Users want to stay aware of their todo items by displaying them prominently on their desktop wallpaper, with automatic updates as tasks change throughout the day.

### 1.4 Target Users
Single user (personal use case) - the project author.

---

## 2. Goals and Non-Goals

### 2.1 Goals (MVP)
- Parse todo.txt and done.txt files
- Render incomplete todos on a base image with configurable styling
- Display summary statistics (completed today/this week, remaining, priority counts)
- Support priority-based color coding
- Auto-limit displayed todos based on available space
- Cross-platform support (Linux, Windows, macOS)
- Minimal external dependencies

### 2.2 Non-Goals (Deferred)
- Scheduling setup (user configures cron/Task Scheduler separately)
- Running todo-cli commands directly (read files only for v1)
- Graphical configuration interface
- Multiple wallpaper themes/templates
- Email notifications or other integrations

---

## 3. Functional Requirements

### 3.1 Input Sources
- **todo.txt file**: Contains incomplete tasks in todo.txt format
  - Format: `[line_number] [creation_date] [(priority)] task description +project @context`
  - Example: `11 2026-04-09 (A) Task description +project @context`
- **done.txt file**: Contains completed tasks
  - Format: `x completion_date [creation_date] task description +project @context`
  - Example: `x 2024-09-24 Add portainer agent to RTL TCP/AMR server +homeassistant @home`
- **Base image**: Any image format supported by Pillow (PNG, JPG, BMP, etc.)

### 3.2 Output
- **Updated image**: Same format as base image, with rendered text overlay
- **Configurable output path**

### 3.3 Core Features

#### 3.3.1 Todo Display
- Display only incomplete todos (from todo.txt)
- Show configurable elements:
  - Line numbers (configurable to hide)
  - Creation dates (configurable to hide)
  - Priority markers (configurable to hide)
  - Task description with project tags (+project) and context tags (@context)
- Color-code by priority category
- Single-line per todo (truncate with ellipsis if too long)
- Auto-limit based on available space or configured maximum

#### 3.3.2 Sorting
- **Primary sort**: Priority category importance (order defined in config)
- **Secondary sort** (within category):
  1. Items without creation dates (in todo.txt order)
  2. Items with creation dates (oldest first)

#### 3.3.3 Priority Categories
- Fully dynamic, user-defined categories
- Each category has:
  - Name (e.g., "high", "medium", "low")
  - Array of priority letters (e.g., ["A"], ["B"], ["C"])
  - Color (hex, RGB tuple, or color name)
- Category importance determined by order in config
- Special buckets (auto-generated):
  - "Other": Priorities not in any defined category
  - "No Priority": Items without priority markers
- Default categories:
  - high: [A] - red
  - medium: [B] - orange
  - low: [C] - yellow

#### 3.3.4 Statistics Section
- Display in header area with border box
- **Time-based stats**:
  - Completed Today (count from done.txt with today's completion date)
  - Completed This Week (count from done.txt with completion date in current week, Monday-Sunday)
- **Task stats**:
  - Remaining incomplete (total count from todo.txt)
  - Category counts (e.g., High: X, Medium: Y, Low: Z)
- **Layout**: Multi-line format, auto-wrap up to 3 lines
  - Line 1: Time-based stats
  - Line 2: Remaining + category counts
  - Line 3: Additional categories if needed
- **Styling**:
  - White text (configurable)
  - White border box (configurable)
  - Border width: 2px (configurable)
  - Padding: Linear ratio based on font size
- Hide categories with zero items

#### 3.3.5 Text Rendering
- **Font**: DejaVu Sans (default), configurable path
  - Supports absolute paths or font names
  - Font name search across system directories
- **Font size**: Configurable
- **Position**: Percentage-based (x%, y%) converted to pixels using floor()
- **Alignment**: Left-aligned
- **Line spacing**: 2x font size (default, not configurable in v1)
- **Stats-to-todos spacing**: 2x font size
- **Line numbers**:
  - Color: Gray (configurable)
  - Fixed column alignment (pad based on max line number width)
  - Configurable spacing after numbers (default: 4 spaces)
  - Only shown on first line of wrapped todos
- **Text wrapping**:
  - Todo items wrap to maximum 2 lines
  - Wraps at word boundaries
  - Second line indented to align with text (after line number)
  - Truncated with ellipsis if exceeds 2 lines
- **Stats wrapping**:
  - Project and context stats wrap to maximum 2 lines
  - Continuation lines indented with 2 spaces

#### 3.3.6 Project and Context Statistics
- **Project stats** (show_project_stats config option):
  - For each project tag (+project) found in todos and done items
  - Display: completed count, total count, percent complete
  - Format: `Projects: +project1: 5/10 (50%) | +project2: 2/3 (67%)`

- **Context stats** (show_context_stats config option):
  - For each context tag (@context) found in todos and done items
  - Display: completed count, total count, percent complete
  - Format: `Contexts: @home: 3/5 (60%) | @work: 1/4 (25%)`

- **Config flags**:
  - `show_project_stats`: Boolean, default true
  - `show_context_stats`: Boolean, default true
  - Set to false to hide these statistics from display

- **Display**:
  - Only shown if there are projects/contexts
  - Sorted alphabetically by name
  - Hidden when disabled via config

#### 3.3.7 Date/Time Handling
- **Timezone**: Configurable IANA timezone (e.g., "America/New_York")
  - Default: System local timezone
  - Used for "Today" and "This Week" calculations
- **Week definition**: Monday-Sunday
- **Date format**: ISO format (YYYY-MM-DD) from todo.txt

---

## 4. Technical Requirements

### 4.1 Platform
- Cross-platform: Linux, Windows, macOS

### 4.2 Technology Stack
- **Language**: Python 3.11+
- **Package manager**: `uv`
- **Dependencies**:
  - Pillow (external) - image manipulation
  - tomllib (built-in) - TOML config parsing
  - zoneinfo (built-in) - timezone handling

### 4.3 Project Structure
Modular package organized by responsibilities:
```
todo_background/
├── __init__.py
├── __main__.py          # Entry point
├── cli.py               # CLI argument parsing
├── config.py            # Config loading, validation, default generation
├── parser.py            # Todo.txt and done.txt parsing
├── stats.py             # Statistics calculation
├── renderer.py          # Image rendering
├── models.py            # Data classes/models
└── utils.py             # Utilities (color parsing, timezone, etc.)
```

### 4.4 Configuration
- **Format**: TOML
- **Location**:
  - Linux/macOS: `~/.config/todo-bg/config.toml`
  - Windows: `%APPDATA%\todo-bg\config.toml`
  - Override via `--config` flag
- **Auto-creation**: Generate default config if not found
- **Structure**: Nested tables for priority categories

---

## 5. Configuration Schema

### 5.1 Minimal Default Config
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

### 5.2 All Available Options
```toml
# Required fields
base_image = "~/wallpaper_base.png"
output_image = "~/wallpaper_output.png"
todo_file = "~/todo.txt"
done_file = "~/done.txt"
font_path = "DejaVu Sans"
font_size = 24
text_position_x = 5  # percentage
text_position_y = 5  # percentage

# Optional fields
timezone = "America/New_York"  # IANA timezone, defaults to system timezone
max_todos = 20  # Maximum todos to display, defaults to auto-calculated based on space
show_line_numbers = true  # Show line numbers from todo.txt
show_creation_date = true  # Show creation dates
show_priority_marker = true  # Show priority markers like (A), (B)
show_project_stats = true  # Show project (+project) statistics
show_context_stats = true  # Show context (@context) statistics
line_number_color = "gray"  # Color for line numbers
line_number_spacing = 4  # Spaces between line number and text
border_width = 2  # Stats box border width in pixels

# Stats styling
[stats]
text_color = "white"
border_color = "white"

# Priority categories (dynamic, order determines importance)
[priority_categories.high]
priorities = ["A"]
color = "red"

[priority_categories.medium]
priorities = ["B"]
color = "orange"

[priority_categories.low]
priorities = ["C"]
color = "yellow"

# Special buckets for uncategorized items
[special_buckets.other]
color = "white"

[special_buckets.no_priority]
color = "white"
```

### 5.3 Color Format Support
- **Hex codes**: `"#FF0000"`, `"#FFA500"`
- **RGB tuples**: `[255, 0, 0]` or `(255, 0, 0)`
- **Color names**: Limited list - `white`, `black`, `gray`, `red`, `green`, `blue`, `yellow`, `orange`, `purple`, `cyan`, `magenta`, `pink`, `brown`

---

## 6. Command-Line Interface

### 6.1 Installation & Entry Point
- **Package name**: `todo_background`
- **Command name**: `todo-bg`
- **Installation**: `uv tool install .`
- **Development**: `uv run todo-bg`

### 6.2 CLI Flags
```
todo-bg [OPTIONS]

Options:
  --config <path>      Custom config file path
  -h, --help           Show help message
  -V, --version        Show version number
  -v, --verbose        Verbose output (debug info, warnings, parsing details)
  -q, --quiet          Quiet mode (errors only)
  --dry-run            Preview output without writing image
  --init               Create default config file (prompts if exists)
```

### 6.3 Flag Behaviors

#### --config
- Specify custom config file path
- Works with --init to create config at custom location

#### --verbose
- Show detailed execution info:
  - Config file loaded
  - Number of todos/done items parsed
  - Warnings for skipped/malformed lines
  - Truncation details
  - Success message with output path

#### --quiet
- Suppress all output except errors
- Cannot be used with --dry-run (exits with error)

#### --dry-run
- **Normal mode**: Output plain text preview (no colors/formatting)
  - Stats lines
  - Todo items as they would appear
  - Truncation notice if applicable
- **With --verbose**: Add debugging info before preview
  - Config paths
  - Image dimensions
  - Parsing stats
  - Calculation details
- **With --quiet**: Exit with error (conflicting flags)

#### --init
- Create default config file
- If config exists: Prompt for confirmation before overwriting
- With --config: Create at custom path
- Auto-create parent directories
- Log creation message (shown in normal/verbose modes)

---

## 7. Error Handling

### 7.1 Exit Codes
- `0` - Success
- `1` - Config error (parse error, validation error, missing config)
- `2` - Input file error (base image not found, can't read files)
- `3` - Output error (output directory doesn't exist, can't write)
- `4` - Image processing error (can't open/decode image, rendering error)
- `5` - General/unexpected error

### 7.2 Error Messages
- Always include descriptive text
- Output to stderr
- Examples:
  - `Error: Base image not found at '/path/to/image.png'`
  - `Config validation error: Priority 'A' is duplicated in categories 'high' and 'medium'`
  - `Error: Invalid timezone 'Amercia/New_York'. Use IANA timezone names like 'America/New_York'`

### 7.3 File Handling Errors

#### Missing Files
- **todo.txt or done.txt missing**:
  - Log error to stderr
  - Continue with empty data for that file
  - Still generate output image

- **Base image missing**:
  - Log error
  - Exit with code 2

- **Output directory doesn't exist**:
  - Log error
  - Exit with code 3

#### Font Not Found
- Log error
- Fall back to Pillow default font
- Continue execution

#### Parsing Errors
- Skip malformed lines in todo.txt/done.txt
- Log warning with line number and content
- Continue processing remaining lines
- In verbose mode: Show aggregated count of skipped lines

#### Done.txt Items Missing Dates
- Exclude from date-based statistics
- Log aggregated warning in verbose mode: "X completed items missing dates, excluded from date-based statistics"

### 7.4 Config Validation
- **Strategy**: Validate as much as possible in one pass
- **Stop conditions**: Stop deeper validation if encountering blocking errors
  - Example: Malformed YAML stops field validation
  - Example: Invalid priority_categories structure stops category validation
- **Output**: Show all collected errors, then exit
- **Invalid timezone**: Log error and exit (no fallback)
- **Duplicate priorities across categories**: Log error and exit
- **Priority gaps**: Log warning (e.g., high: A,B, medium: D - missing C)
  - No warning for undefined priorities beyond configured range (G-Z not defined is OK)

---

## 8. Validation Rules

### 8.1 Priority Categories
- **No duplicate priorities**: Priority letter cannot appear in multiple categories (error)
- **Gap detection**: Warn if defined priorities have gaps (e.g., A, B, D without C)
- **No warning for undefined range**: Missing G-Z is acceptable if only A-F defined
- **Empty categories**: Hidden from stats display if no items match

### 8.2 Config File Validation
- Validate on every startup
- User-edited configs with errors: Show all errors and exit (no fallback to defaults)

---

## 9. Output Behavior

### 9.1 Success Output
- **Silent on success**: No output if no errors/warnings
- **Normal mode**: Show only warnings and errors (if any)
- **Verbose mode**: Show detailed execution steps
- **Quiet mode**: Only show errors

### 9.2 First Run
- Config directory creation: Show message in normal/verbose modes
- Config file creation: Show message in normal/verbose modes
- Suppressed in quiet mode

---

## 10. Future Enhancements (Post-MVP)

### 10.1 Deferred Features
- Configurable priority colors (hardcoded for v1)
- Configurable line spacing
- Configurable stats format (single-line vs multi-line)
- Background box/overlay for text readability
- Running todo.sh commands directly
- Scheduling setup scripts/documentation
- Configurable date format
- Multiple wallpaper templates/themes
- Stats abbreviation/smart formatting
- Installation packaging (PyPI, system packages)

### 10.2 Documentation Expansion
- Comprehensive README with examples
- Configuration reference guide
- Troubleshooting guide
- Screenshots/examples
- Contributing guidelines

---

## 11. Development & Installation

### 11.1 Documentation Files
Create minimal documentation:
- **README.md**: Brief overview with links to INSTALL.md and DEVELOPMENT.md
- **INSTALL.md**: Installation instructions for end users
- **DEVELOPMENT.md**: Setup for developers
- **LICENSE**: MIT license text

### 11.2 Project Metadata
- **Author**: Todo Background Team
- **License**: MIT
- **Description**: "Automatically update desktop wallpaper images with todo.txt task lists and statistics"
- **Version**: 0.1.0
- **Python**: >=3.11
- **Dependencies**: Pillow

---

## 12. Success Criteria

### 12.1 MVP Complete When:
- ✓ All core features implemented
- ✓ Config validation working
- ✓ Todo/done parsing handles all specified formats
- ✓ Image rendering works on all platforms
- ✓ CLI flags functional
- ✓ Error handling comprehensive
- ✓ Basic documentation created
- ✓ Successfully renders wallpaper from personal todo.txt files

### 12.2 Acceptance Testing
- Parse valid and malformed todo.txt files
- Handle missing files gracefully
- Validate config with various error conditions
- Test on Linux and Windows
- Verify timezone handling across timezones
- Test truncation with varying image sizes
- Verify priority sorting and coloring

---

## 13. Open Questions & Decisions Log

All questions resolved during PRD creation. Key decisions:
- TOML over YAML (built-in support in Python 3.11+)
- Nested table format for priority categories
- Minimal external dependencies (Pillow only)
- Silent on success (Unix philosophy)
- Dynamic priority categories for flexibility
- Percentage-based positioning for resolution independence

---

**Document Status**: Ready for Implementation
**Next Steps**: Begin implementation following modular structure outlined in Section 4.3
