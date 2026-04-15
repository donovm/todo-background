# Installation Guide

## Requirements

- Python 3.11 or higher
- `uv` package manager (recommended) or `pip`

## Installing uv

If you don't have `uv` installed:

```bash
# Linux/macOS
curl -LsSf https://astral.sh/uv/install.sh | sh

# Windows (PowerShell)
powershell -c "irm https://astral.sh/uv/install.ps1 | iex"
```

Or visit [https://github.com/astral-sh/uv](https://github.com/astral-sh/uv) for more installation options.

## Installation Methods

### Method 1: Using uv (Recommended)

Install as a tool (isolated environment):

```bash
# Clone the repository
git clone https://github.com/yourusername/todo_background.git
cd todo_background

# Install with uv
uv tool install .
```

The `todo-bg` command will be available in your PATH.

### Method 2: Using pip

```bash
# Clone the repository
git clone https://github.com/yourusername/todo_background.git
cd todo_background

# Install with pip
pip install .
```

## First Run

After installation, initialize the configuration:

```bash
todo-bg --init
```

This creates a default configuration file at:
- **Linux/macOS**: `~/.config/todo-bg/config.toml`
- **Windows**: `%APPDATA%\todo-bg\config.toml`

## Configuration

Edit the configuration file to set your paths:

```bash
# Linux/macOS
nano ~/.config/todo-bg/config.toml

# Windows
notepad %APPDATA%\todo-bg\config.toml
```

Required settings:
- `base_image` - Path to your wallpaper base image
- `output_image` - Path where the updated wallpaper will be saved
- `todo_file` - Path to your todo.txt file
- `done_file` - Path to your done.txt file

## Setting Your Wallpaper

After running `todo-bg`, set the output image as your desktop wallpaper:

### Linux (GNOME)
```bash
gsettings set org.gnome.desktop.background picture-uri "file:///path/to/output_image.png"
```

### Linux (KDE)
Use System Settings → Appearance → Wallpaper

### macOS
```bash
osascript -e 'tell application "Finder" to set desktop picture to POSIX file "/path/to/output_image.png"'
```

### Windows
Right-click the output image → "Set as desktop background"

## Automating Updates

### Linux/macOS (cron)

Edit your crontab:
```bash
crontab -e
```

Add a line to run every 5 minutes:
```
*/5 * * * * /path/to/todo-bg
```

### Windows (Task Scheduler)

1. Open Task Scheduler
2. Create Basic Task
3. Set trigger (e.g., every 5 minutes)
4. Set action: Start a program
5. Program: `todo-bg` (or full path if not in PATH)

## Verification

Test your installation:

```bash
# Check version
todo-bg --version

# Preview output without writing
todo-bg --dry-run

# Run with verbose output
todo-bg --verbose
```

## Troubleshooting

**Command not found:**
- Ensure the installation directory is in your PATH
- Try `python -m todo_background` instead

**Config not found:**
- Run `todo-bg --init` to create default config
- Or specify config path: `todo-bg --config /path/to/config.toml`

**Font not found:**
- Install DejaVu Sans font or specify a different font in config
- The tool will fall back to system default if configured font is missing

**Image errors:**
- Verify `base_image` path exists and is readable
- Ensure output directory exists and is writable
- Check image format is supported by Pillow (PNG, JPG, BMP, etc.)

## Uninstallation

### Using uv
```bash
uv tool uninstall todo-background
```

### Using pip
```bash
pip uninstall todo-background
```

Remove configuration:
```bash
# Linux/macOS
rm -rf ~/.config/todo-bg

# Windows
rmdir /s %APPDATA%\todo-bg
```
