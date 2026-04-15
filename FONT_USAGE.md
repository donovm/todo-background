# Font Configuration Guide

The `font_path` configuration option supports two modes:

## Mode 1: Absolute Path

Specify the full path to a font file:

```toml
font_path = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
```

**Pros:**
- Explicit and guaranteed to work if the path is correct
- No ambiguity

**Cons:**
- Not portable across systems
- Requires knowing exact font location

## Mode 2: Font Name

Specify just the font name, and the tool will search system font directories:

```toml
font_path = "Arial"
```

The tool will search for the first matching font file. For example, "Arial" will match:
- `Arial.ttf`
- `Arial-Regular.ttf`
- `arial.ttf`
- etc.

**Pros:**
- Portable across systems
- Simpler configuration

**Cons:**
- May match different font files on different systems
- Need to ensure the font is installed

## Finding Available Fonts

Use the `--list-fonts` command to see all available fonts on your system:

```bash
todo-bg --list-fonts
```

This will show:
- All font directories searched
- Font names and their full paths
- Example configuration

## Search Behavior

The font search looks in these directories (in order):

**Linux:**
- `/usr/share/fonts/truetype/dejavu`
- `/usr/share/fonts/truetype/msttcorefonts`
- `/usr/share/fonts/truetype/liberation`
- `/usr/share/fonts/truetype`
- `/usr/share/fonts/TTF`
- `/usr/share/fonts`
- `/usr/local/share/fonts`
- `~/.fonts`
- `~/.local/share/fonts`

**Windows:**
- `C:/Windows/Fonts`

**macOS:**
- `/System/Library/Fonts`
- `/Library/Fonts`
- `~/Library/Fonts`

## Examples

### By Name
```toml
# Simple name - matches first "Arial" found
font_path = "Arial"

# Name with spaces - matches "DejaVu Sans"
font_path = "DejaVu Sans"

# Will search for DejaVuSans.ttf, DejaVu-Sans.ttf, etc.
```

### By Absolute Path
```toml
# Linux
font_path = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

# Windows
font_path = "C:/Windows/Fonts/Arial.ttf"

# macOS
font_path = "/Library/Fonts/Arial.ttf"

# User fonts with tilde expansion
font_path = "~/.local/share/fonts/CustomFont.ttf"
```

## Fallback Behavior

If the font cannot be found:
1. An error message is printed to stderr
2. The system default font is used
3. The program continues running

The error message includes:
- Which font was requested
- Tip to use `--list-fonts` to see available fonts
- Example of using a full path
