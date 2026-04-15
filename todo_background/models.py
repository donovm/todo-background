"""
Data models for todo_background.

Contains data classes for Todo items, Statistics, Configuration, etc.
"""

from dataclasses import dataclass, field
from datetime import date
from enum import IntEnum
from pathlib import Path


class ExitCode(IntEnum):
    """Exit codes for the application."""
    SUCCESS = 0
    CONFIG_ERROR = 1
    INPUT_FILE_ERROR = 2
    OUTPUT_ERROR = 3
    IMAGE_ERROR = 4
    GENERAL_ERROR = 5


@dataclass
class Todo:
    """Represents a single todo item."""
    line_number: int
    description: str
    priority: str | None = None
    creation_date: date | None = None
    projects: list[str] = field(default_factory=list)
    contexts: list[str] = field(default_factory=list)
    raw_text: str = ""

    def __str__(self) -> str:
        """Return the formatted todo string for display."""
        parts = []
        if self.priority:
            parts.append(f"({self.priority})")
        if self.creation_date:
            parts.append(self.creation_date.isoformat())
        parts.append(self.description)
        return " ".join(parts)


@dataclass
class DoneItem:
    """Represents a completed todo item from done.txt."""
    description: str
    completion_date: date | None = None
    creation_date: date | None = None
    priority: str | None = None
    projects: list[str] = field(default_factory=list)
    contexts: list[str] = field(default_factory=list)
    raw_text: str = ""


@dataclass
class PriorityCategory:
    """Represents a priority category configuration."""
    name: str
    priorities: list[str]
    color: tuple[int, int, int]  # RGB tuple


@dataclass
class ProjectContextStats:
    """Statistics for a single project or context."""
    name: str
    completed: int = 0
    total: int = 0

    @property
    def percent_complete(self) -> float:
        """Calculate percentage complete."""
        if self.total == 0:
            return 0.0
        return (self.completed / self.total) * 100


@dataclass
class Stats:
    """Statistics calculated from todo and done items."""
    completed_today: int = 0
    completed_this_week: int = 0
    remaining_incomplete: int = 0
    category_counts: dict[str, int] = field(default_factory=dict)
    other_count: int = 0
    no_priority_count: int = 0
    project_stats: list[ProjectContextStats] = field(default_factory=list)
    context_stats: list[ProjectContextStats] = field(default_factory=list)
    timestamp: str = ""  # ISO format timestamp of when stats were calculated (YYYY-MM-DDTHH:MM)


@dataclass
class StatsConfig:
    """Configuration for stats display."""
    text_color: tuple[int, int, int] = (255, 255, 255)  # white
    border_color: tuple[int, int, int] = (255, 255, 255)  # white


@dataclass
class SpecialBuckets:
    """Configuration for special priority buckets."""
    other_color: tuple[int, int, int] = (255, 255, 255)  # white
    no_priority_color: tuple[int, int, int] = (255, 255, 255)  # white


@dataclass
class Config:
    """Application configuration."""
    # Required fields
    base_image: Path
    output_image: Path
    todo_file: Path
    done_file: Path
    font_path: str
    font_size: int
    text_position_x: float  # percentage
    text_position_y: float  # percentage

    # Optional fields with defaults
    timezone: str | None = None  # None means use system timezone
    max_todos: int | None = None  # None means auto-calculate
    show_line_numbers: bool = True
    show_creation_date: bool = True
    show_priority_marker: bool = True
    show_project_stats: bool = True
    show_context_stats: bool = True
    line_number_color: tuple[int, int, int] = (128, 128, 128)  # gray
    line_number_spacing: int = 4
    border_width: int = 2

    # Complex nested configs
    stats: StatsConfig = field(default_factory=StatsConfig)
    priority_categories: list[PriorityCategory] = field(default_factory=list)
    special_buckets: SpecialBuckets = field(default_factory=SpecialBuckets)

    def get_priority_category(self, priority: str | None) -> PriorityCategory | None:
        """Get the category for a given priority letter."""
        if priority is None:
            return None
        for category in self.priority_categories:
            if priority in category.priorities:
                return category
        return None

    def get_priority_color(self, priority: str | None) -> tuple[int, int, int]:
        """Get the color for a given priority."""
        if priority is None:
            return self.special_buckets.no_priority_color
        category = self.get_priority_category(priority)
        if category:
            return category.color
        return self.special_buckets.other_color
