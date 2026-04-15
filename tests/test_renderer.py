"""Tests for todo_background.renderer module."""

from datetime import date
from pathlib import Path

from todo_background.models import (
    Todo,
    Stats,
    Config,
    PriorityCategory,
)
from todo_background.renderer import (
    calculate_text_position,
    calculate_max_width,
    sort_todos,
    format_todo_line,
    render_dry_run,
    get_font,
    wrap_text,
)


def create_test_config():
    """Create a test configuration."""
    return Config(
        base_image=Path("/tmp/base.png"),
        output_image=Path("/tmp/output.png"),
        todo_file=Path("/tmp/todo.txt"),
        done_file=Path("/tmp/done.txt"),
        font_path="DejaVu Sans",
        font_size=24,
        text_position_x=10.0,
        text_position_y=5.0,
        priority_categories=[
            PriorityCategory(name="high", priorities=["A"], color=(255, 0, 0)),
            PriorityCategory(name="medium", priorities=["B"], color=(255, 165, 0)),
            PriorityCategory(name="low", priorities=["C"], color=(255, 255, 0)),
        ],
    )


class TestCalculateTextPosition:
    """Tests for calculate_text_position function."""

    def test_percentage_to_pixels(self):
        """Test converting percentage to pixel coordinates."""
        x, y = calculate_text_position(1920, 1080, 10.0, 5.0)
        assert x == 192  # floor(1920 * 10 / 100)
        assert y == 54   # floor(1080 * 5 / 100)

    def test_zero_percentage(self):
        """Test zero percentages."""
        x, y = calculate_text_position(1920, 1080, 0.0, 0.0)
        assert x == 0
        assert y == 0

    def test_full_percentage(self):
        """Test 100% percentages."""
        x, y = calculate_text_position(1920, 1080, 100.0, 100.0)
        assert x == 1920
        assert y == 1080

    def test_floor_rounding(self):
        """Test that floor is used for rounding."""
        x, y = calculate_text_position(100, 100, 33.33, 66.66)
        assert x == 33  # floor(33.33)
        assert y == 66  # floor(66.66)


class TestCalculateMaxWidth:
    """Tests for calculate_max_width function."""

    def test_max_width_calculation(self):
        """Test max width with default padding."""
        max_width = calculate_max_width(1920, 192)
        # 1920 - 192 - (1920 * 5 / 100) = 1920 - 192 - 96 = 1632
        assert max_width == 1632

    def test_max_width_custom_padding(self):
        """Test max width with custom padding."""
        max_width = calculate_max_width(1920, 192, padding_percent=10.0)
        # 1920 - 192 - (1920 * 10 / 100) = 1920 - 192 - 192 = 1536
        assert max_width == 1536


class TestSortTodos:
    """Tests for sort_todos function."""

    def test_sort_by_priority_category(self):
        """Test that todos are sorted by priority category."""
        config = create_test_config()
        todos = [
            Todo(line_number=1, description="Low", priority="C"),
            Todo(line_number=2, description="High", priority="A"),
            Todo(line_number=3, description="Medium", priority="B"),
        ]

        sorted_list = sort_todos(todos, config)
        assert sorted_list[0].priority == "A"
        assert sorted_list[1].priority == "B"
        assert sorted_list[2].priority == "C"

    def test_sort_no_priority_last(self):
        """Test that no-priority todos come last."""
        config = create_test_config()
        todos = [
            Todo(line_number=1, description="No priority"),
            Todo(line_number=2, description="High", priority="A"),
        ]

        sorted_list = sort_todos(todos, config)
        assert sorted_list[0].priority == "A"
        assert sorted_list[1].priority is None

    def test_sort_by_date_within_category(self):
        """Test sorting by date within same category."""
        config = create_test_config()
        todos = [
            Todo(line_number=1, description="Newer", priority="A", creation_date=date(2026, 4, 10)),
            Todo(line_number=2, description="Older", priority="A", creation_date=date(2026, 4, 5)),
            Todo(line_number=3, description="No date", priority="A"),
        ]

        sorted_list = sort_todos(todos, config)
        # No date first, then oldest to newest
        assert sorted_list[0].description == "No date"
        assert sorted_list[1].description == "Older"
        assert sorted_list[2].description == "Newer"


class TestFormatTodoLine:
    """Tests for format_todo_line function."""

    def test_format_simple_todo(self):
        """Test formatting simple todo."""
        config = create_test_config()
        config.show_line_numbers = False
        config.show_creation_date = False
        config.show_priority_marker = False

        todo = Todo(line_number=1, description="Simple task")
        result = format_todo_line(todo, 3, config)
        assert result == "Simple task"

    def test_format_with_priority(self):
        """Test formatting with priority marker."""
        config = create_test_config()
        config.show_line_numbers = False
        config.show_creation_date = False
        config.show_priority_marker = True

        todo = Todo(line_number=1, description="Task", priority="A")
        result = format_todo_line(todo, 3, config)
        assert "(A)" in result

    def test_format_with_line_number(self):
        """Test formatting with line number."""
        config = create_test_config()
        config.show_line_numbers = True
        config.show_creation_date = False
        config.show_priority_marker = False
        config.line_number_spacing = 4

        todo = Todo(line_number=1, description="Task")
        result = format_todo_line(todo, 3, config)
        # Line number should be right-justified to width 3
        assert "  1    " in result

    def test_format_with_date(self):
        """Test formatting with creation date."""
        config = create_test_config()
        config.show_line_numbers = False
        config.show_creation_date = True
        config.show_priority_marker = False

        todo = Todo(line_number=1, description="Task", creation_date=date(2026, 4, 10))
        result = format_todo_line(todo, 3, config)
        assert "2026-04-10" in result


class TestWrapText:
    """Tests for wrap_text function."""

    def test_wrap_text_single_line(self):
        """Test that short text returns single line."""
        from PIL import Image, ImageDraw, ImageFont

        # Create a simple test image and draw context
        img = Image.new('RGB', (100, 100))
        draw = ImageDraw.Draw(img)
        font = ImageFont.load_default()

        # Short text that fits
        lines = wrap_text("Short text", font, 200, draw, max_lines=2)
        assert len(lines) == 1
        assert lines[0] == "Short text"

    def test_wrap_text_to_two_lines(self):
        """Test that long text wraps to two lines without ellipsis."""
        from PIL import Image, ImageDraw, ImageFont

        img = Image.new('RGB', (100, 100))
        draw = ImageDraw.Draw(img)
        font = ImageFont.load_default()

        # Long text that needs wrapping but fits in 2 lines
        long_text = "This is a very long text that wraps"
        lines = wrap_text(long_text, font, 100, draw, max_lines=2)

        # Should have 2 lines
        assert len(lines) >= 1
        assert len(lines) <= 2

        # Each line should not be empty
        for line in lines:
            assert len(line) > 0

        # Should NOT have ellipsis if text fits in 2 lines
        assert not lines[-1].endswith("...")

    def test_wrap_text_truncates_after_max_lines(self):
        """Test that text is truncated with ellipsis after max_lines."""
        from PIL import Image, ImageDraw, ImageFont

        img = Image.new('RGB', (100, 100))
        draw = ImageDraw.Draw(img)
        font = ImageFont.load_default()

        # Very long text that exceeds 2 lines
        very_long_text = " ".join(["word"] * 50)
        lines = wrap_text(very_long_text, font, 100, draw, max_lines=2)

        # Should have exactly 2 lines
        assert len(lines) == 2

        # Last line should have ellipsis because text was truncated
        assert lines[-1].endswith("...")

    def test_wrap_text_no_ellipsis_when_fits(self):
        """Test that ellipsis is NOT added when text fits exactly in max_lines."""
        from PIL import Image, ImageDraw, ImageFont

        img = Image.new('RGB', (200, 100))
        draw = ImageDraw.Draw(img)
        font = ImageFont.load_default()

        # Text that fits in exactly 2 lines
        text = "First line of text here second line of text"
        lines = wrap_text(text, font, 150, draw, max_lines=2)

        # Should have 1-2 lines
        assert len(lines) >= 1
        assert len(lines) <= 2

        # Last line should NOT have ellipsis
        assert not lines[-1].endswith("...")


class TestGetFont:
    """Tests for get_font function."""

    def test_get_font_returns_font_object(self):
        """Test that get_font returns a font object."""
        # Should fall back to default if font not found
        font = get_font("NonExistentFont", 24)
        assert font is not None

    def test_get_font_with_absolute_path(self):
        """Test loading font with absolute path."""
        # This will fail if path doesn't exist, but should not crash
        font = get_font("/nonexistent/path/font.ttf", 24)
        assert font is not None  # Should fall back to default

    def test_get_font_with_name_only(self):
        """Test loading font with name only."""
        # Try a common font name - should either find it or fall back to default
        font = get_font("Arial", 24)
        assert font is not None


class TestRenderDryRun:
    """Tests for render_dry_run function."""

    def test_dry_run_returns_lines(self):
        """Test that dry run returns list of lines."""
        config = create_test_config()
        todos = [
            Todo(line_number=1, description="Task 1", priority="A"),
        ]
        stats = Stats(remaining_incomplete=1, category_counts={"high": 1})

        lines = render_dry_run(todos, stats, config)
        assert isinstance(lines, list)
        assert len(lines) > 0

    def test_dry_run_contains_stats(self):
        """Test that dry run output contains stats."""
        config = create_test_config()
        stats = Stats(completed_today=5, completed_this_week=10)

        lines = render_dry_run([], stats, config)
        all_text = "\n".join(lines)
        assert "Completed Today: 5" in all_text
        assert "This Week: 10" in all_text

    def test_dry_run_verbose_adds_info(self):
        """Test that verbose mode adds extra info."""
        config = create_test_config()
        stats = Stats()

        lines_normal = render_dry_run([], stats, config, verbose=False)
        lines_verbose = render_dry_run([], stats, config, verbose=True)

        assert len(lines_verbose) > len(lines_normal)
