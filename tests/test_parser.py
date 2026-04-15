"""Tests for todo_background.parser module."""

from datetime import date

from todo_background.parser import (
    parse_todo_line,
    parse_done_line,
    parse_date,
)


class TestParseDate:
    """Tests for parse_date function."""

    def test_parse_valid_date(self):
        """Test parsing valid ISO date."""
        assert parse_date("2026-04-10") == date(2026, 4, 10)
        assert parse_date("2024-01-01") == date(2024, 1, 1)
        assert parse_date("2023-12-31") == date(2023, 12, 31)

    def test_parse_invalid_date(self):
        """Test parsing invalid dates returns None."""
        assert parse_date("invalid") is None
        assert parse_date("2026/04/10") is None
        assert parse_date("04-10-2026") is None
        assert parse_date("") is None


class TestParseTodoLine:
    """Tests for parse_todo_line function."""

    def test_parse_simple_todo(self):
        """Test parsing a simple todo without priority or date."""
        todo = parse_todo_line("Simple task description", 1)
        assert todo is not None
        assert todo.line_number == 1
        assert todo.description == "Simple task description"
        assert todo.priority is None
        assert todo.creation_date is None

    def test_parse_todo_with_priority(self):
        """Test parsing todo with priority."""
        todo = parse_todo_line("(A) High priority task", 1)
        assert todo is not None
        assert todo.priority == "A"
        assert "High priority task" in todo.description

    def test_parse_todo_with_date(self):
        """Test parsing todo with creation date."""
        todo = parse_todo_line("2026-04-10 Task with date", 1)
        assert todo is not None
        assert todo.creation_date == date(2026, 4, 10)
        assert "Task with date" in todo.description

    def test_parse_todo_with_priority_and_date(self):
        """Test parsing todo with both priority and date."""
        todo = parse_todo_line("(A) 2026-04-10 Important task", 1)
        assert todo is not None
        assert todo.priority == "A"
        assert todo.creation_date == date(2026, 4, 10)
        assert "Important task" in todo.description

    def test_parse_todo_with_project(self):
        """Test parsing todo with project tag."""
        todo = parse_todo_line("Task description +myproject", 1)
        assert todo is not None
        assert "myproject" in todo.projects
        assert "+myproject" in todo.description

    def test_parse_todo_with_context(self):
        """Test parsing todo with context tag."""
        todo = parse_todo_line("Task description @home", 1)
        assert todo is not None
        assert "home" in todo.contexts
        assert "@home" in todo.description

    def test_parse_todo_with_multiple_tags(self):
        """Test parsing todo with multiple projects and contexts."""
        todo = parse_todo_line("Task +project1 +project2 @home @work", 1)
        assert todo is not None
        assert "project1" in todo.projects
        assert "project2" in todo.projects
        assert "home" in todo.contexts
        assert "work" in todo.contexts

    def test_parse_todo_with_line_number_prefix(self):
        """Test parsing todo with line number prefix (from todo.sh ls)."""
        todo = parse_todo_line("11 2026-04-09 test", 1)
        assert todo is not None
        assert todo.line_number == 11
        assert todo.creation_date == date(2026, 4, 9)
        assert "test" in todo.description

    def test_parse_todo_full_format(self):
        """Test parsing a complete todo line."""
        todo = parse_todo_line("42 (B) 2026-04-08 Complete task +project @context", 1)
        assert todo is not None
        assert todo.line_number == 42
        assert todo.priority == "B"
        assert todo.creation_date == date(2026, 4, 8)
        assert "Complete task" in todo.description
        assert "project" in todo.projects
        assert "context" in todo.contexts

    def test_parse_empty_line(self):
        """Test parsing empty line returns None."""
        assert parse_todo_line("", 1) is None
        assert parse_todo_line("   ", 1) is None
        assert parse_todo_line("\n", 1) is None

    def test_parse_todo_preserves_raw_text(self):
        """Test that raw_text is preserved."""
        line = "(A) 2026-04-10 Important task +project"
        todo = parse_todo_line(line, 1)
        assert todo is not None
        assert todo.raw_text == line


class TestParseDoneLine:
    """Tests for parse_done_line function."""

    def test_parse_done_with_completion_date(self):
        """Test parsing done item with completion date."""
        done = parse_done_line("x 2026-04-10 Completed task")
        assert done is not None
        assert done.completion_date == date(2026, 4, 10)
        assert "Completed task" in done.description

    def test_parse_done_with_both_dates(self):
        """Test parsing done item with completion and creation dates."""
        done = parse_done_line("x 2026-04-10 2026-04-05 Completed task")
        assert done is not None
        assert done.completion_date == date(2026, 4, 10)
        assert done.creation_date == date(2026, 4, 5)

    def test_parse_done_with_projects_contexts(self):
        """Test parsing done item with tags."""
        done = parse_done_line("x 2026-04-10 Task +project @context")
        assert done is not None
        assert "project" in done.projects
        assert "context" in done.contexts

    def test_parse_done_without_x_returns_none(self):
        """Test that lines not starting with x return None."""
        assert parse_done_line("Not a done item") is None
        assert parse_done_line("(A) Active task") is None

    def test_parse_done_empty_line(self):
        """Test parsing empty line returns None."""
        assert parse_done_line("") is None
        assert parse_done_line("   ") is None

    def test_parse_done_preserves_raw_text(self):
        """Test that raw_text is preserved."""
        line = "x 2026-04-10 Completed task +project"
        done = parse_done_line(line)
        assert done is not None
        assert done.raw_text == line

    def test_parse_real_done_example(self):
        """Test parsing the example from PRD."""
        line = "x 2024-09-24 Add portainer agent to RTL TCP/AMR server for monitoring +homeassistant +portainer @home"
        done = parse_done_line(line)
        assert done is not None
        assert done.completion_date == date(2024, 9, 24)
        assert "homeassistant" in done.projects
        assert "portainer" in done.projects
        assert "home" in done.contexts
