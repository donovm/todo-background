"""Tests for todo_background.models module."""

from datetime import date

from todo_background.models import (
    ExitCode,
    Todo,
    DoneItem,
    PriorityCategory,
    Stats,
    SpecialBuckets,
    Config,
    ProjectContextStats,
)


class TestExitCode:
    """Tests for ExitCode enum."""

    def test_exit_codes_are_integers(self):
        """Test that exit codes are proper integers."""
        assert ExitCode.SUCCESS == 0
        assert ExitCode.CONFIG_ERROR == 1
        assert ExitCode.INPUT_FILE_ERROR == 2
        assert ExitCode.OUTPUT_ERROR == 3
        assert ExitCode.IMAGE_ERROR == 4
        assert ExitCode.GENERAL_ERROR == 5


class TestTodo:
    """Tests for Todo dataclass."""

    def test_todo_creation(self):
        """Test creating a Todo."""
        todo = Todo(
            line_number=1,
            description="Test task",
            priority="A",
            creation_date=date(2026, 4, 10),
            projects=["project1"],
            contexts=["home"],
            raw_text="(A) 2026-04-10 Test task +project1 @home",
        )
        assert todo.line_number == 1
        assert todo.description == "Test task"
        assert todo.priority == "A"
        assert todo.creation_date == date(2026, 4, 10)
        assert "project1" in todo.projects
        assert "home" in todo.contexts

    def test_todo_defaults(self):
        """Test Todo default values."""
        todo = Todo(line_number=1, description="Simple task")
        assert todo.priority is None
        assert todo.creation_date is None
        assert todo.projects == []
        assert todo.contexts == []
        assert todo.raw_text == ""

    def test_todo_str(self):
        """Test Todo string representation."""
        todo = Todo(
            line_number=1,
            description="Test task",
            priority="A",
            creation_date=date(2026, 4, 10),
        )
        result = str(todo)
        assert "(A)" in result
        assert "2026-04-10" in result
        assert "Test task" in result

    def test_todo_str_no_priority(self):
        """Test Todo string without priority."""
        todo = Todo(line_number=1, description="Test task")
        result = str(todo)
        assert "(A)" not in result
        assert "Test task" in result


class TestDoneItem:
    """Tests for DoneItem dataclass."""

    def test_done_item_creation(self):
        """Test creating a DoneItem."""
        done = DoneItem(
            description="Completed task",
            completion_date=date(2026, 4, 10),
            creation_date=date(2026, 4, 5),
        )
        assert done.description == "Completed task"
        assert done.completion_date == date(2026, 4, 10)
        assert done.creation_date == date(2026, 4, 5)

    def test_done_item_defaults(self):
        """Test DoneItem default values."""
        done = DoneItem(description="Task")
        assert done.completion_date is None
        assert done.creation_date is None
        assert done.priority is None
        assert done.projects == []
        assert done.contexts == []


class TestProjectContextStats:
    """Tests for ProjectContextStats dataclass."""

    def test_percent_complete_calculation(self):
        """Test percent_complete property."""
        stats = ProjectContextStats(name="test", completed=5, total=10)
        assert stats.percent_complete == 50.0

    def test_percent_complete_zero_total(self):
        """Test percent_complete with zero total."""
        stats = ProjectContextStats(name="test", completed=0, total=0)
        assert stats.percent_complete == 0.0

    def test_percent_complete_all_done(self):
        """Test percent_complete when all completed."""
        stats = ProjectContextStats(name="test", completed=10, total=10)
        assert stats.percent_complete == 100.0


class TestStats:
    """Tests for Stats dataclass."""

    def test_stats_defaults(self):
        """Test Stats default values."""
        stats = Stats()
        assert stats.completed_today == 0
        assert stats.completed_this_week == 0
        assert stats.remaining_incomplete == 0
        assert stats.category_counts == {}
        assert stats.other_count == 0
        assert stats.no_priority_count == 0
        assert stats.project_stats == []
        assert stats.context_stats == []

    def test_stats_with_values(self):
        """Test Stats with custom values."""
        stats = Stats(
            completed_today=5,
            completed_this_week=20,
            remaining_incomplete=15,
            category_counts={"high": 3, "medium": 7, "low": 5},
            other_count=2,
            no_priority_count=3,
            project_stats=[ProjectContextStats(name="proj", completed=2, total=5)],
            context_stats=[ProjectContextStats(name="ctx", completed=1, total=3)],
        )
        assert stats.completed_today == 5
        assert stats.completed_this_week == 20
        assert stats.category_counts["high"] == 3
        assert len(stats.project_stats) == 1
        assert len(stats.context_stats) == 1


class TestConfig:
    """Tests for Config dataclass."""

    def test_config_get_priority_category(self):
        """Test getting priority category."""
        from pathlib import Path
        config = Config(
            base_image=Path("/tmp/base.png"),
            output_image=Path("/tmp/output.png"),
            todo_file=Path("/tmp/todo.txt"),
            done_file=Path("/tmp/done.txt"),
            font_path="DejaVu Sans",
            font_size=24,
            text_position_x=5.0,
            text_position_y=5.0,
            priority_categories=[
                PriorityCategory(name="high", priorities=["A"], color=(255, 0, 0)),
                PriorityCategory(name="medium", priorities=["B", "C"], color=(255, 165, 0)),
            ],
        )

        cat = config.get_priority_category("A")
        assert cat is not None
        assert cat.name == "high"

        cat = config.get_priority_category("B")
        assert cat is not None
        assert cat.name == "medium"

        cat = config.get_priority_category("Z")
        assert cat is None

        cat = config.get_priority_category(None)
        assert cat is None

    def test_config_get_priority_color(self):
        """Test getting priority color."""
        from pathlib import Path
        config = Config(
            base_image=Path("/tmp/base.png"),
            output_image=Path("/tmp/output.png"),
            todo_file=Path("/tmp/todo.txt"),
            done_file=Path("/tmp/done.txt"),
            font_path="DejaVu Sans",
            font_size=24,
            text_position_x=5.0,
            text_position_y=5.0,
            priority_categories=[
                PriorityCategory(name="high", priorities=["A"], color=(255, 0, 0)),
            ],
            special_buckets=SpecialBuckets(
                other_color=(128, 128, 128),
                no_priority_color=(200, 200, 200),
            ),
        )

        # Known priority
        assert config.get_priority_color("A") == (255, 0, 0)

        # Unknown priority (other)
        assert config.get_priority_color("Z") == (128, 128, 128)

        # No priority
        assert config.get_priority_color(None) == (200, 200, 200)
