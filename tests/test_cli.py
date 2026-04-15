"""Tests for todo_background.cli module."""

import pytest
from pathlib import Path

from todo_background.cli import parse_args
from todo_background.models import ExitCode


class TestParseArgs:
    """Tests for parse_args function."""

    def test_parse_no_args(self):
        """Test parsing with no arguments."""
        args = parse_args([])
        assert args.config is None
        assert args.verbose is False
        assert args.quiet is False
        assert args.dry_run is False
        assert args.init is False

    def test_parse_config_short(self):
        """Test parsing -c/--config argument."""
        args = parse_args(["-c", "/path/to/config.toml"])
        assert args.config == Path("/path/to/config.toml")

    def test_parse_config_long(self):
        """Test parsing --config argument."""
        args = parse_args(["--config", "/path/to/config.toml"])
        assert args.config == Path("/path/to/config.toml")

    def test_parse_verbose_short(self):
        """Test parsing -v flag."""
        args = parse_args(["-v"])
        assert args.verbose is True

    def test_parse_verbose_long(self):
        """Test parsing --verbose flag."""
        args = parse_args(["--verbose"])
        assert args.verbose is True

    def test_parse_quiet_short(self):
        """Test parsing -q flag."""
        args = parse_args(["-q"])
        assert args.quiet is True

    def test_parse_quiet_long(self):
        """Test parsing --quiet flag."""
        args = parse_args(["--quiet"])
        assert args.quiet is True

    def test_parse_dry_run(self):
        """Test parsing --dry-run flag."""
        args = parse_args(["--dry-run"])
        assert args.dry_run is True

    def test_parse_init(self):
        """Test parsing --init flag."""
        args = parse_args(["--init"])
        assert args.init is True

    def test_parse_multiple_flags(self):
        """Test parsing multiple flags together."""
        args = parse_args(["--verbose", "--dry-run", "-c", "/path/config.toml"])
        assert args.verbose is True
        assert args.dry_run is True
        assert args.config == Path("/path/config.toml")

    def test_parse_list_fonts(self):
        """Test parsing --list-fonts flag."""
        args = parse_args(["--list-fonts"])
        assert args.list_fonts is True

    def test_version_flag_raises_systemexit(self):
        """Test that --version raises SystemExit."""
        with pytest.raises(SystemExit) as exc_info:
            parse_args(["--version"])
        assert exc_info.value.code == 0

    def test_help_flag_raises_systemexit(self):
        """Test that --help raises SystemExit."""
        with pytest.raises(SystemExit) as exc_info:
            parse_args(["--help"])
        assert exc_info.value.code == 0


class TestRunConflictingFlags:
    """Tests for conflicting flag handling."""

    def test_dry_run_and_quiet_conflict(self):
        """Test that --dry-run and --quiet conflict is detected in run."""
        from todo_background.cli import run
        args = parse_args(["--dry-run", "--quiet"])

        result = run(args)
        assert result == ExitCode.CONFIG_ERROR


class TestExitCodes:
    """Tests for correct exit code values."""

    def test_exit_code_values(self):
        """Test that exit codes match PRD specification."""
        assert ExitCode.SUCCESS == 0
        assert ExitCode.CONFIG_ERROR == 1
        assert ExitCode.INPUT_FILE_ERROR == 2
        assert ExitCode.OUTPUT_ERROR == 3
        assert ExitCode.IMAGE_ERROR == 4
        assert ExitCode.GENERAL_ERROR == 5
