"""Tests for todo_background.config module."""

import pytest
import tempfile
from pathlib import Path

from todo_background.config import (
    get_default_config_path,
    get_default_config_content,
    create_default_config,
    load_config,
    parse_config,
    ConfigValidationError,
)


class TestGetDefaultConfigPath:
    """Tests for get_default_config_path function."""

    def test_returns_path(self):
        """Test that function returns a Path object."""
        path = get_default_config_path()
        assert isinstance(path, Path)

    def test_path_ends_with_config_toml(self):
        """Test that path ends with config.toml."""
        path = get_default_config_path()
        assert path.name == "config.toml"

    def test_path_contains_todo_bg(self):
        """Test that path contains todo-bg directory."""
        path = get_default_config_path()
        assert "todo-bg" in str(path)


class TestGetDefaultConfigContent:
    """Tests for get_default_config_content function."""

    def test_returns_valid_toml(self):
        """Test that default config is valid TOML."""
        import tomllib
        content = get_default_config_content()
        # Should not raise
        config = tomllib.loads(content)
        assert isinstance(config, dict)

    def test_contains_required_fields(self):
        """Test that default config has required fields."""
        import tomllib
        content = get_default_config_content()
        config = tomllib.loads(content)

        assert "base_image" in config
        assert "output_image" in config
        assert "todo_file" in config
        assert "done_file" in config
        assert "font_path" in config
        assert "font_size" in config
        assert "text_position_x" in config
        assert "text_position_y" in config

    def test_contains_priority_categories(self):
        """Test that default config has priority categories."""
        import tomllib
        content = get_default_config_content()
        config = tomllib.loads(content)

        assert "priority_categories" in config
        assert "high" in config["priority_categories"]
        assert "medium" in config["priority_categories"]
        assert "low" in config["priority_categories"]


class TestCreateDefaultConfig:
    """Tests for create_default_config function."""

    def test_creates_config_file(self):
        """Test that config file is created."""
        with tempfile.TemporaryDirectory() as tmpdir:
            config_path = Path(tmpdir) / "config.toml"
            create_default_config(config_path, quiet=True)
            assert config_path.exists()

    def test_creates_parent_directories(self):
        """Test that parent directories are created."""
        with tempfile.TemporaryDirectory() as tmpdir:
            config_path = Path(tmpdir) / "subdir" / "another" / "config.toml"
            create_default_config(config_path, quiet=True)
            assert config_path.exists()
            assert config_path.parent.exists()

    def test_created_config_is_valid(self):
        """Test that created config is valid TOML."""
        import tomllib
        with tempfile.TemporaryDirectory() as tmpdir:
            config_path = Path(tmpdir) / "config.toml"
            create_default_config(config_path, quiet=True)

            with open(config_path, "rb") as f:
                config = tomllib.load(f)
            assert "base_image" in config


class TestLoadConfig:
    """Tests for load_config function."""

    def test_load_valid_config(self):
        """Test loading a valid config file."""
        with tempfile.TemporaryDirectory() as tmpdir:
            config_path = Path(tmpdir) / "config.toml"
            create_default_config(config_path, quiet=True)
            config = load_config(config_path)
            assert config.font_size == 24

    def test_load_missing_file_raises(self):
        """Test that missing file raises FileNotFoundError."""
        with pytest.raises(FileNotFoundError):
            load_config(Path("/nonexistent/config.toml"))

    def test_load_invalid_toml_raises(self):
        """Test that invalid TOML raises ConfigValidationError."""
        with tempfile.TemporaryDirectory() as tmpdir:
            config_path = Path(tmpdir) / "config.toml"
            config_path.write_text("invalid toml [[[[")

            with pytest.raises(ConfigValidationError, match="Invalid TOML"):
                load_config(config_path)


class TestParseConfig:
    """Tests for parse_config function."""

    def test_parse_minimal_config(self):
        """Test parsing minimal valid config."""
        raw = {
            "base_image": "/tmp/base.png",
            "output_image": "/tmp/output.png",
            "todo_file": "/tmp/todo.txt",
            "done_file": "/tmp/done.txt",
            "font_path": "DejaVu Sans",
            "font_size": 24,
            "text_position_x": 5,
            "text_position_y": 5,
        }
        config = parse_config(raw)
        assert config.font_size == 24
        assert config.text_position_x == 5

    def test_parse_missing_required_field(self):
        """Test that missing required field raises error."""
        raw = {
            "base_image": "/tmp/base.png",
            # Missing other required fields
        }
        with pytest.raises(ConfigValidationError, match="Missing required field"):
            parse_config(raw)

    def test_parse_priority_categories(self):
        """Test parsing priority categories."""
        raw = {
            "base_image": "/tmp/base.png",
            "output_image": "/tmp/output.png",
            "todo_file": "/tmp/todo.txt",
            "done_file": "/tmp/done.txt",
            "font_path": "DejaVu Sans",
            "font_size": 24,
            "text_position_x": 5,
            "text_position_y": 5,
            "priority_categories": {
                "high": {"priorities": ["A"], "color": "red"},
                "medium": {"priorities": ["B", "C"], "color": "#FFA500"},
            },
        }
        config = parse_config(raw)
        assert len(config.priority_categories) == 2
        assert config.priority_categories[0].name == "high"
        assert config.priority_categories[0].color == (255, 0, 0)

    def test_parse_duplicate_priorities_raises(self):
        """Test that duplicate priorities raise error."""
        raw = {
            "base_image": "/tmp/base.png",
            "output_image": "/tmp/output.png",
            "todo_file": "/tmp/todo.txt",
            "done_file": "/tmp/done.txt",
            "font_path": "DejaVu Sans",
            "font_size": 24,
            "text_position_x": 5,
            "text_position_y": 5,
            "priority_categories": {
                "high": {"priorities": ["A"], "color": "red"},
                "medium": {"priorities": ["A"], "color": "orange"},  # Duplicate A
            },
        }
        with pytest.raises(ConfigValidationError, match="duplicated"):
            parse_config(raw)
