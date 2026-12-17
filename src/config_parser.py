"""Синтаксический разбор учебного конфигурационного языка.

Разбор выполняет специализированная библиотека lark: мы только
описываем грамматику языка, а сам парсер строит библиотека.
"""

from lark import Lark, Transformer
from lark.exceptions import UnexpectedInput

GRAMMAR = r"""
start: decl*

decl: NAME ":" value ";"

?value: NUMBER            -> num
      | "+" NUMBER        -> num
      | "-" NUMBER        -> neg_num
      | STRING            -> string
      | array
      | "|" expr "|"      -> calc

array: "(" [value ("," value)*] ")"

?expr: expr "+" term      -> add
     | expr "-" term      -> sub
     | term

?term: term "*" factor    -> mul
     | factor

?factor: NUMBER           -> num
       | "-" factor       -> neg
       | NAME             -> ref
       | "min" "(" expr ("," expr)* ")" -> minimum
       | "(" expr ")"

NAME: /[_a-z]+/
NUMBER: /\d+\.?\d*([eE][+-]?\d+)?/
STRING: /'[^']*'/
COMMENT: /\/\/[^\n]*/

%ignore COMMENT
%ignore /\s+/
"""


class ConfigError(Exception):
    """Ошибка в тексте на учебном конфигурационном языке."""


def to_number(text):
    """Превращает текст числа в int или float."""
    if any(sign in text for sign in ".eE"):
        return float(text)
    return int(text)


class ToTree(Transformer):
    """Превращает дерево lark в простые кортежи вида (тип, данные)."""

    def start(self, declarations):
        return declarations

    def decl(self, parts):
        name, value = parts
        return (str(name), value)

    def num(self, parts):
        return ("num", to_number(str(parts[0])))

    def neg_num(self, parts):
        return ("num", -to_number(str(parts[0])))

    def string(self, parts):
        return ("str", str(parts[0])[1:-1])

    def array(self, parts):
        return ("arr", [item for item in parts if item is not None])

    def calc(self, parts):
        return parts[0]

    def add(self, parts):
        return ("bin", "+", parts[0], parts[1])

    def sub(self, parts):
        return ("bin", "-", parts[0], parts[1])

    def mul(self, parts):
        return ("bin", "*", parts[0], parts[1])

    def neg(self, parts):
        return ("bin", "-", ("num", 0), parts[0])

    def ref(self, parts):
        return ("ref", str(parts[0]))

    def minimum(self, parts):
        return ("min", list(parts))


PARSER = Lark(GRAMMAR, parser="lalr")


def parse_text(text):
    """Разбирает текст и возвращает список объявлений (имя, дерево)."""
    try:
        tree = PARSER.parse(text)
    except UnexpectedInput as error:
        raise ConfigError(
            f"Синтаксическая ошибка: строка {error.line}, "
            f"столбец {error.column}"
        ) from error
    return ToTree().transform(tree)
