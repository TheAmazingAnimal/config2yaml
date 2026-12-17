"""Вывод словаря в формате YAML (небольшой самописный вывод)."""

from math import inf


def format_float(number):
    """Записывает вещественное число так, чтобы YAML понял его."""
    if number == inf:
        return ".inf"
    if number == -inf:
        return "-.inf"
    text = repr(number)
    mantissa, _, rest = text.partition("e")
    if rest and "." not in mantissa:
        return f"{mantissa}.0e{rest}"
    return text


def scalar(value):
    """Записывает число, строку или пустой массив в одну строку."""
    if isinstance(value, str):
        return "'" + value.replace("'", "''") + "'"
    if isinstance(value, float):
        return format_float(value)
    if isinstance(value, list):
        return "[]"
    return str(value)


def list_lines(items):
    """Возвращает строки YAML для непустого списка (без отступа)."""
    lines = []
    for item in items:
        if isinstance(item, list) and item:
            inner = list_lines(item)
            lines.append("- " + inner[0])
            lines.extend("  " + line for line in inner[1:])
        else:
            lines.append("- " + scalar(item))
    return lines


def to_yaml(constants):
    """Преобразует словарь констант в текст YAML."""
    lines = []
    for name, value in constants.items():
        if isinstance(value, list) and value:
            lines.append(f"{name}:")
            lines.extend("  " + line for line in list_lines(value))
        else:
            lines.append(f"{name}: {scalar(value)}")
    return "\n".join(lines) + "\n" if lines else ""
