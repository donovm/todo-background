"""
Entry point for the todo_background package.

Allows running the package with: python -m todo_background
"""

import sys

from todo_background.cli import parse_args, run


def main() -> int:
    """Main entry point for the todo-bg command."""
    args = parse_args()
    return run(args)


if __name__ == "__main__":
    sys.exit(main())
