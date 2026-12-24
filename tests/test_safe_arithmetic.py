import unittest

from safe_arithmetic import evaluate_expression


class ArithmeticTests(unittest.TestCase):
    def assert_rejected(self, expression):
        self.assertTrue(evaluate_expression(expression).startswith("Error:"))

    def test_precedence_and_parentheses(self):
        self.assertEqual(evaluate_expression("2 + 3 * 4"), 14)
        self.assertEqual(evaluate_expression("(2 + 3) * 4"), 20)

    def test_basic_operators(self):
        for expression, expected in [
            ("1 + 4", 5), ("10 - 7", 3), ("3 * 7", 21),
            ("10 / 4", 2.5), ("10 // 4", 2), ("10 % 4", 2),
            ("2 ** 8", 256), ("2 ** -2", 0.25),
        ]:
            with self.subTest(expression=expression):
                self.assertEqual(evaluate_expression(expression), expected)

    def test_unary_and_decimal(self):
        self.assertEqual(evaluate_expression("  -3.5 + +2  "), -1.5)
        self.assertEqual(evaluate_expression("2.5e2 - 50"), 200.0)

    def test_division_by_zero(self):
        self.assertEqual(evaluate_expression("1 / 0"), "Error: Division by zero.")

    def test_non_arithmetic_nodes_are_rejected(self):
        for expression in ["abs(2)", "value", "True", "'hello'", "[1, 2]", "1 < 2",
                           "3 & 1", "2j", "1e999", "(1).real"]:
            with self.subTest(expression=expression):
                self.assert_rejected(expression)

    def test_non_real_result_is_rejected(self):
        self.assert_rejected("(-1) ** 0.5")

    def test_invalid_syntax(self):
        for expression in ["", "1 +", "(2 + 3", None]:
            with self.subTest(expression=expression):
                self.assert_rejected(expression)

    def test_input_length_limit(self):
        self.assert_rejected(" " * 257)

    def test_ast_complexity_limit(self):
        self.assert_rejected("+".join(["1"] * 30))

    def test_exponent_limit(self):
        self.assert_rejected("2 ** 101")
        self.assert_rejected("2 ** -101")
        self.assertEqual(evaluate_expression("2 ** 100"), 2 ** 100)

    def test_magnitude_limit(self):
        self.assert_rejected("10 ** 100 * 10")
        self.assert_rejected("1e101")
        self.assertEqual(evaluate_expression("10 ** 100"), 10 ** 100)


if __name__ == "__main__":
    unittest.main()
