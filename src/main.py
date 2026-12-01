"""Command line interface for the variant 1 converter."""

import argparse
import sys
from pathlib import Path

from config_converter import ConfigSyntaxError, convert_file


def main(argv: list[str] | None = None) -> int:
    """Convert one input file and write XML to standard output."""
    parser = argparse.ArgumentParser(description="Конвертер конфигурации в XML")
    parser.add_argument("--input", "-i", type=Path, required=True)
    args = parser.parse_args(argv)
    try:
        sys.stdout.write(convert_file(args.input))
    except (ConfigSyntaxError, OSError, UnicodeError) as error:
        print(f"Ошибка: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
