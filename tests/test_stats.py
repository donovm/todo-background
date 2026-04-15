"""Tests for todo_background.stats module."""

import pytest
from datetime import date
from pathlib import Path

from todo_background.models import (
    Todo,
    DoneItem,
    Config,
    PriorityCategory,
    ProjectContextStats,
)
from todo_background.stats import calculate_stats, format_stats_lines, calculate_project_context_stats


def create_test_config(priority_categories=None):
    """Create a test configuration."""
    if priority_categories is None:
        priority_categories = [
            PriorityCategory(name="high", priorities=["A"], color=(255, 0, 0)),
            PriorityCategory(name="medium", priorities=["B"], color=(255, 165, 0)),
            PriorityCategory(name="low", priorities=["C"], color=(255, 255, 0)),
        ]
    return Config(
        base_image=Path("/tmp/base.png"),
        output_image=Path("/tmp/output.png"),
        todo_file=Path("/tmp/todo.txt"),
        done_file=Path("/tmp/done.txt"),
        font_path="DejaVu Sans",
        font_size=24,
        text_position_x=5.0,
        text_position_y=5.0,
        timezone="UTC",
        priority_categories=priority_categories,
    )


class TestCalculateStats:
    """Tests for calculate_stats function."""

    def test_empty_lists(self):
        """Test stats with no todos or done items."""
        config = create_test_config()
        stats = calculate_stats([], [], config)

        assert stats.completed_today == 0
        assert stats.completed_this_week == 0
        assert stats.remaining_incomplete == 0
        assert stats.other_count == 0
        assert stats.no_priority_count == 0

    def test_remaining_incomplete_count(self):
        """Test counting remaining incomplete todos."""
        config = create_test_config()
        todos = [
            Todo(line_number=1, description="Task 1"),
            Todo(line_number=2, description="Task 2"),
            Todo(line_number=3, description="Task 3"),
        ]
        stats = calculate_stats(todos, [], config)

        assert stats.remaining_incomplete == 3

    def test_priority_category_counts(self):
        """Test counting todos by priority category."""
        config = create_test_config()
        todos = [
            Todo(line_number=1, description="Task 1", priority="A"),
            Todo(line_number=2, description="Task 2", priority="A"),
            Todo(line_number=3, description="Task 3", priority="B"),
            Todo(line_number=4, description="Task 4", priority="C"),
        ]
        stats = calculate_stats(todos, [], config)

        assert stats.category_counts.get("high", 0) == 2
        assert stats.category_counts.get("medium", 0) == 1
        assert stats.category_counts.get("low", 0) == 1

    def test_other_priority_count(self):
        """Test counting todos with uncategorized priorities."""
        config = create_test_config()
        todos = [
            Todo(line_number=1, description="Task 1", priority="D"),
            Todo(line_number=2, description="Task 2", priority="Z"),
        ]
        stats = calculate_stats(todos, [], config)

        assert stats.other_count == 2

    def test_no_priority_count(self):
        """Test counting todos without priority."""
        config = create_test_config()
        todos = [
            Todo(line_number=1, description="Task 1"),  # No priority
            Todo(line_number=2, description="Task 2"),  # No priority
            Todo(line_number=3, description="Task 3", priority="A"),
        ]
        stats = calculate_stats(todos, [], config)

        assert stats.no_priority_count == 2

    def test_completed_today(self):
        """Test counting items completed today."""
        config = create_test_config()
        from todo_background.utils import get_timezone, get_current_date
        tz = get_timezone("UTC")
        today = get_current_date(tz)

        done_items = [
            DoneItem(description="Done 1", completion_date=today),
            DoneItem(description="Done 2", completion_date=today),
            DoneItem(description="Done 3", completion_date=date(2020, 1, 1)),
        ]
        stats = calculate_stats([], done_items, config)

        assert stats.completed_today == 2

    def test_completed_this_week(self):
        """Test counting items completed this week."""
        config = create_test_config()
        from todo_background.utils import get_timezone, get_current_date, get_week_boundaries
        tz = get_timezone("UTC")
        today = get_current_date(tz)
        monday, sunday = get_week_boundaries(today)

        done_items = [
            DoneItem(description="Done 1", completion_date=monday),
            DoneItem(description="Done 2", completion_date=today),
            DoneItem(description="Done 3", completion_date=sunday),
            DoneItem(description="Old", completion_date=date(2020, 1, 1)),
        ]
        stats = calculate_stats([], done_items, config)

        assert stats.completed_this_week == 3

    def test_done_items_without_dates(self):
        """Test that done items without dates are excluded from date stats."""
        config = create_test_config()
        from todo_background.utils import get_timezone, get_current_date
        tz = get_timezone("UTC")
        today = get_current_date(tz)

        done_items = [
            DoneItem(description="Done 1", completion_date=today),
            DoneItem(description="No date", completion_date=None),
            DoneItem(description="No date 2", completion_date=None),
        ]
        stats = calculate_stats([], done_items, config)

        assert stats.completed_today == 1
        assert stats.completed_this_week == 1


class TestProjectContextStats:
    """Tests for project and context statistics."""

    def test_project_stats_from_todos(self):
        """Test calculating project stats from incomplete todos."""
        todos = [
            Todo(line_number=1, description="Task 1", projects=["projectA"]),
            Todo(line_number=2, description="Task 2", projects=["projectA", "projectB"]),
            Todo(line_number=3, description="Task 3", projects=["projectB"]),
        ]
        stats = calculate_project_context_stats(todos, [], is_project=True, only_from_todos=True)

        assert len(stats) == 2
        # projectA: 0 completed, 2 total
        project_a = next(s for s in stats if s.name == "projectA")
        assert project_a.completed == 0
        assert project_a.total == 2
        assert project_a.percent_complete == 0.0

        # projectB: 0 completed, 2 total
        project_b = next(s for s in stats if s.name == "projectB")
        assert project_b.completed == 0
        assert project_b.total == 2

    def test_project_stats_with_completed(self):
        """Test project stats including completed items."""
        todos = [
            Todo(line_number=1, description="Task 1", projects=["projectA"]),
        ]
        done_items = [
            DoneItem(description="Done 1", projects=["projectA"]),
            DoneItem(description="Done 2", projects=["projectA"]),
        ]
        stats = calculate_project_context_stats(todos, done_items, is_project=True, only_from_todos=True)

        assert len(stats) == 1
        project_a = stats[0]
        assert project_a.completed == 2
        assert project_a.total == 3
        assert project_a.percent_complete == pytest.approx(66.67, rel=0.1)

    def test_context_stats(self):
        """Test calculating context stats."""
        todos = [
            Todo(line_number=1, description="Task 1", contexts=["home"]),
            Todo(line_number=2, description="Task 2", contexts=["work"]),
        ]
        done_items = [
            DoneItem(description="Done 1", contexts=["home"]),
        ]
        stats = calculate_project_context_stats(todos, done_items, is_project=False, only_from_todos=True)

        assert len(stats) == 2
        home = next(s for s in stats if s.name == "home")
        assert home.completed == 1
        assert home.total == 2
        assert home.percent_complete == 50.0

        work = next(s for s in stats if s.name == "work")
        assert work.completed == 0
        assert work.total == 1

    def test_stats_sorted_by_name(self):
        """Test that stats are sorted alphabetically by name."""
        todos = [
            Todo(line_number=1, description="Task", projects=["zebra"]),
            Todo(line_number=2, description="Task", projects=["alpha"]),
            Todo(line_number=3, description="Task", projects=["middle"]),
        ]
        stats = calculate_project_context_stats(todos, [], is_project=True, only_from_todos=True)

        names = [s.name for s in stats]
        assert names == ["alpha", "middle", "zebra"]

    def test_only_from_todos_excludes_done_only_tags(self):
        """Test that only_from_todos=True excludes tags only in done items."""
        todos = [
            Todo(line_number=1, description="Task", projects=["active"]),
        ]
        done_items = [
            DoneItem(description="Done 1", projects=["active"]),
            DoneItem(description="Done 2", projects=["completed_only"]),
        ]

        # With only_from_todos=True, should not include "completed_only"
        stats = calculate_project_context_stats(todos, done_items, is_project=True, only_from_todos=True)
        names = [s.name for s in stats]
        assert names == ["active"]
        assert "completed_only" not in names

        # With only_from_todos=False, should include both
        stats = calculate_project_context_stats(todos, done_items, is_project=True, only_from_todos=False)
        names = [s.name for s in stats]
        assert "active" in names
        assert "completed_only" in names

    def test_percent_complete_zero_total(self):
        """Test that percent_complete handles zero total."""
        stat = ProjectContextStats(name="test", completed=0, total=0)
        assert stat.percent_complete == 0.0

    def test_calculate_stats_includes_project_context(self):
        """Test that calculate_stats includes project and context stats."""
        config = create_test_config()
        todos = [
            Todo(line_number=1, description="Task", projects=["proj"], contexts=["ctx"]),
        ]
        stats = calculate_stats(todos, [], config)

        assert len(stats.project_stats) == 1
        assert stats.project_stats[0].name == "proj"
        assert len(stats.context_stats) == 1
        assert stats.context_stats[0].name == "ctx"


class TestFormatStatsLines:
    """Tests for format_stats_lines function."""

    def test_format_basic_stats(self):
        """Test formatting basic stats."""
        config = create_test_config()
        stats = calculate_stats([], [], config)
        lines = format_stats_lines(stats, config)

        assert len(lines) >= 1
        assert "Completed Today: 0" in lines[0]
        assert "This Week: 0" in lines[0]

    def test_format_with_categories(self):
        """Test formatting stats with category counts."""
        config = create_test_config()
        todos = [
            Todo(line_number=1, description="Task 1", priority="A"),
            Todo(line_number=2, description="Task 2", priority="B"),
        ]
        stats = calculate_stats(todos, [], config)
        lines = format_stats_lines(stats, config)

        # Should have remaining and category counts
        all_text = " ".join(lines)
        assert "Remaining: 2" in all_text
        assert "High: 1" in all_text
        assert "Medium: 1" in all_text

    def test_format_with_project_stats(self):
        """Test formatting stats with project statistics."""
        config = create_test_config()
        todos = [
            Todo(line_number=1, description="Task", projects=["myproject"]),
        ]
        done_items = [
            DoneItem(description="Done", projects=["myproject"]),
        ]
        stats = calculate_stats(todos, done_items, config)
        lines = format_stats_lines(stats, config)

        all_text = "\n".join(lines)
        assert "Projects:" in all_text
        assert "+myproject: 1/2 (50%)" in all_text

    def test_format_with_context_stats(self):
        """Test formatting stats with context statistics."""
        config = create_test_config()
        todos = [
            Todo(line_number=1, description="Task", contexts=["home"]),
        ]
        stats = calculate_stats(todos, [], config)
        lines = format_stats_lines(stats, config)

        all_text = "\n".join(lines)
        assert "Contexts:" in all_text
        assert "@home: 0/1 (0%)" in all_text

    def test_format_hides_project_stats_when_disabled(self):
        """Test that project stats are hidden when disabled."""
        config = create_test_config()
        config.show_project_stats = False
        todos = [
            Todo(line_number=1, description="Task", projects=["myproject"]),
        ]
        stats = calculate_stats(todos, [], config)
        lines = format_stats_lines(stats, config)

        all_text = "\n".join(lines)
        assert "Projects:" not in all_text

    def test_format_hides_context_stats_when_disabled(self):
        """Test that context stats are hidden when disabled."""
        config = create_test_config()
        config.show_context_stats = False
        todos = [
            Todo(line_number=1, description="Task", contexts=["home"]),
        ]
        stats = calculate_stats(todos, [], config)
        lines = format_stats_lines(stats, config)

        all_text = "\n".join(lines)
        assert "Contexts:" not in all_text

    def test_format_hides_empty_project_stats(self):
        """Test that project line is hidden when no projects exist."""
        config = create_test_config()
        todos = [
            Todo(line_number=1, description="Task without project"),
        ]
        stats = calculate_stats(todos, [], config)
        lines = format_stats_lines(stats, config)

        all_text = "\n".join(lines)
        assert "Projects:" not in all_text

    def test_format_wraps_many_projects(self):
        """Test that many projects are wrapped to multiple lines."""
        config = create_test_config()
        todos = [
            Todo(line_number=1, description="Task 1", projects=["proj1"]),
            Todo(line_number=2, description="Task 2", projects=["proj2"]),
            Todo(line_number=3, description="Task 3", projects=["proj3"]),
            Todo(line_number=4, description="Task 4", projects=["proj4"]),
            Todo(line_number=5, description="Task 5", projects=["proj5"]),
            Todo(line_number=6, description="Task 6", projects=["proj6"]),
        ]
        stats = calculate_stats(todos, [], config)
        lines = format_stats_lines(stats, config)

        # Should have multiple lines for projects
        project_lines = [line for line in lines if "proj" in line.lower()]
        # With 6 projects, should wrap to 2 lines (3 per line)
        assert len(project_lines) >= 1
        assert len(project_lines) <= 2

    def test_format_wraps_many_contexts(self):
        """Test that many contexts are wrapped to multiple lines."""
        config = create_test_config()
        todos = [
            Todo(line_number=1, description="Task 1", contexts=["ctx1"]),
            Todo(line_number=2, description="Task 2", contexts=["ctx2"]),
            Todo(line_number=3, description="Task 3", contexts=["ctx3"]),
            Todo(line_number=4, description="Task 4", contexts=["ctx4"]),
            Todo(line_number=5, description="Task 5", contexts=["ctx5"]),
        ]
        stats = calculate_stats(todos, [], config)
        lines = format_stats_lines(stats, config)

        # Should have context lines
        context_lines = [line for line in lines if "ctx" in line.lower()]
        assert len(context_lines) >= 1
        assert len(context_lines) <= 2
