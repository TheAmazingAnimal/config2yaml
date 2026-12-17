"""Тесты конвертера учебного конфигурационного языка в YAML."""

import unittest

from src.config_parser import ConfigError
from src.main import convert


class TestValues(unittest.TestCase):
    """Числа, строки, массивы и комментарии."""

    def test_comment_is_ignored(self):
        self.assertEqual(convert("// просто комментарий\n"), "")

    def test_comment_after_declaration(self):
        self.assertEqual(convert("a: 1; // тут тоже\n"), "a: 1\n")

    def test_integer(self):
        self.assertEqual(convert("a: 42;"), "a: 42\n")

    def test_float_with_exponent(self):
        self.assertEqual(convert("a: 1.5e2;"), "a: 150.0\n")

    def test_negative_exponent(self):
        self.assertEqual(convert("a: 5e-1;"), "a: 0.5\n")

    def test_signed_numbers(self):
        self.assertEqual(convert("a: -3; b: +4;"), "a: -3\nb: 4\n")

    def test_string(self):
        self.assertEqual(convert("s: 'Привет мир';"), "s: 'Привет мир'\n")

    def test_empty_array(self):
        self.assertEqual(convert("a: ();"), "a: []\n")

    def test_array(self):
        expected = "a:\n  - 1\n  - 'x'\n"
        self.assertEqual(convert("a: (1, 'x');"), expected)

    def test_nested_array(self):
        expected = "a:\n  - - 1\n    - 2\n  - []\n"
        self.assertEqual(convert("a: ((1, 2), ());"), expected)


class TestExpressions(unittest.TestCase):
    """Константные выражения |...|."""

    def test_add_and_sub(self):
        self.assertEqual(convert("a: |10 + 5 - 3|;"), "a: 12\n")

    def test_multiplication_priority(self):
        self.assertEqual(convert("a: |2 + 3 * 4|;"), "a: 14\n")

    def test_brackets(self):
        self.assertEqual(convert("a: |(2 + 3) * 4|;"), "a: 20\n")

    def test_unary_minus(self):
        self.assertEqual(convert("a: |-2 * 3|;"), "a: -6\n")

    def test_min(self):
        self.assertEqual(convert("a: |min(5, 2, 9)|;"), "a: 2\n")

    def test_constant_reference(self):
        text = "x: 10; y: |x + 1|;"
        self.assertEqual(convert(text), "x: 10\ny: 11\n")

    def test_reference_alone(self):
        text = "x: 'abc'; y: |x|;"
        self.assertEqual(convert(text), "x: 'abc'\ny: 'abc'\n")

    def test_min_inside_expression(self):
        text = "x: 7; y: |min(x, 3) * 2 + min(1, x)|;"
        self.assertEqual(convert(text), "x: 7\ny: 7\n")

    def test_expression_inside_array(self):
        text = "x: 2; a: (|x + 1|, (|x * x|));"
        expected = "x: 2\na:\n  - 3\n  - - 4\n"
        self.assertEqual(convert(text), expected)

    def test_float_arithmetic(self):
        self.assertEqual(convert("a: |1e1 + 1|;"), "a: 11.0\n")


class TestErrors(unittest.TestCase):
    """Ошибки должны выявляться с понятными сообщениями."""

    def test_missing_semicolon(self):
        with self.assertRaises(ConfigError):
            convert("a: 1")

    def test_bad_name(self):
        with self.assertRaises(ConfigError):
            convert("Abc: 1;")

    def test_unclosed_array(self):
        with self.assertRaises(ConfigError):
            convert("a: (1, 2;")

    def test_trailing_comma(self):
        with self.assertRaises(ConfigError):
            convert("a: (1, );")

    def test_unclosed_string(self):
        with self.assertRaises(ConfigError):
            convert("a: 'abc;")

    def test_error_has_position(self):
        with self.assertRaises(ConfigError) as context:
            convert("a: 1;\nb: ;")
        self.assertIn("строка 2", str(context.exception))

    def test_undefined_constant(self):
        with self.assertRaises(ConfigError) as context:
            convert("a: |b + 1|;")
        self.assertIn("не объявлена", str(context.exception))

    def test_duplicate_constant(self):
        with self.assertRaises(ConfigError):
            convert("a: 1; a: 2;")

    def test_string_in_arithmetic(self):
        with self.assertRaises(ConfigError):
            convert("a: |'x' + 1|;")

    def test_array_in_min(self):
        with self.assertRaises(ConfigError):
            convert("a: |min((1, 2), 3)|;")


class TestExamples(unittest.TestCase):
    """Примеры из папки examples должны конвертироваться без ошибок."""

    def convert_file(self, path):
        with open(path, encoding="utf-8") as file:
            return convert(file.read())

    def test_web_server(self):
        result = self.convert_file("examples/web_server.conf")
        self.assertIn("max_connections: 1000\n", result)
        self.assertIn("limit: 1000\n", result)

    def test_game_level(self):
        result = self.convert_file("examples/game_level.conf")
        self.assertIn("enemy_hp: 150\n", result)
        self.assertIn("  - 40\n", result)


if __name__ == "__main__":
    unittest.main()
