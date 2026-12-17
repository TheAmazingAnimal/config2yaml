"""Командная строка: stdin (учебный язык) -> stdout (YAML)."""

import sys

from .config_parser import ConfigError, parse_text
from .evaluator import evaluate_all
from .yaml_out import to_yaml


def convert(text):
    """Полный путь: текст на учебном языке -> текст YAML."""
    declarations = parse_text(text)
    return to_yaml(evaluate_all(declarations))


def main():
    """Читает stdin, печатает YAML; при ошибке пишет в stderr."""
    try:
        sys.stdout.write(convert(sys.stdin.read()))
    except ConfigError as error:
        print(error, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
