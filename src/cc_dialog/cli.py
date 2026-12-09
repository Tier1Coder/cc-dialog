"""Command-line entry point: `cc-dialog setup | bench | serve`."""

import sys


def main(argv: list[str] | None = None) -> int:
    """Run a cc-dialog command. Commands arrive in later stages."""
    args = sys.argv[1:] if argv is None else argv
    print(f"cc-dialog: command not implemented yet: {' '.join(args) or '(none)'}", file=sys.stderr)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
