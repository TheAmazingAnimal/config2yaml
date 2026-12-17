"""Вычисление констант на этапе трансляции."""

from .config_parser import ConfigError


def check_number(value, where):
    """Проверяет, что значение является числом."""
    is_number = isinstance(value, (int, float))
    if not is_number or isinstance(value, bool):
        raise ConfigError(f"Ожидалось число в {where}")
    return value


def calc_binary(node, constants):
    """Вычисляет операцию + - * над двумя операндами."""
    _, operation, left_node, right_node = node
    left = check_number(evaluate(left_node, constants), operation)
    right = check_number(evaluate(right_node, constants), operation)
    if operation == "+":
        return left + right
    if operation == "-":
        return left - right
    return left * right


def calc_min(node, constants):
    """Вычисляет функцию min(...)."""
    values = [evaluate(item, constants) for item in node[1]]
    return min(check_number(value, "min") for value in values)


def calc_ref(node, constants):
    """Возвращает значение ранее объявленной константы."""
    name = node[1]
    if name not in constants:
        raise ConfigError(f"Константа '{name}' не объявлена")
    return constants[name]


def calc_array(node, constants):
    """Вычисляет все элементы массива."""
    return [evaluate(item, constants) for item in node[1]]


def calc_literal(node, constants):
    """Число или строка уже являются значениями."""
    return node[1]


HANDLERS = {
    "num": calc_literal,
    "str": calc_literal,
    "arr": calc_array,
    "ref": calc_ref,
    "bin": calc_binary,
    "min": calc_min,
}


def evaluate(node, constants):
    """Вычисляет узел дерева и возвращает значение."""
    return HANDLERS[node[0]](node, constants)


def evaluate_all(declarations):
    """Вычисляет объявления по порядку и возвращает словарь имя->значение."""
    constants = {}
    for name, node in declarations:
        if name in constants:
            raise ConfigError(f"Константа '{name}' объявлена повторно")
        constants[name] = evaluate(node, constants)
    return constants
