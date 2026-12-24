"""Bounded arithmetic evaluator for JARVIS voice commands."""

import ast
import math
import operator

_MAX_INPUT_LENGTH = 256
_MAX_AST_NODES = 64
_MAX_MAGNITUDE = 10 ** 100
_MAX_EXPONENT = 100

_BINARY_OPERATORS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.FloorDiv: operator.floordiv,
    ast.Mod: operator.mod,
    ast.Pow: operator.pow,
}
_UNARY_OPERATORS = {ast.UAdd: operator.pos, ast.USub: operator.neg}


def _checked_number(value):
    # Exclude booleans, complex values, and non-finite or oversized numbers.
    if type(value) not in (int, float):
        raise ValueError("Only real numbers are supported")
    if isinstance(value, float) and not math.isfinite(value):
        raise ValueError("Non-finite number")
    if abs(value) > _MAX_MAGNITUDE:
        raise ValueError("Number exceeds the safe calculation limit")
    return value


def _evaluate(node):
    if isinstance(node, ast.Constant):
        return _checked_number(node.value)
    if isinstance(node, ast.UnaryOp) and type(node.op) in _UNARY_OPERATORS:
        return _checked_number(_UNARY_OPERATORS[type(node.op)](_evaluate(node.operand)))
    if isinstance(node, ast.BinOp) and type(node.op) in _BINARY_OPERATORS:
        left = _evaluate(node.left)
        right = _evaluate(node.right)
        if isinstance(node.op, ast.Pow) and abs(right) > _MAX_EXPONENT:
            raise ValueError("Exponent exceeds the safe calculation limit")
        return _checked_number(_BINARY_OPERATORS[type(node.op)](left, right))
    raise ValueError("Only arithmetic expressions are supported")


def evaluate_expression(expression):
    """Return a real arithmetic result or the assistant's usual error string."""
    if not isinstance(expression, str) or len(expression) > _MAX_INPUT_LENGTH:
        return "Error: Expression is too long or invalid."
    try:
        tree = ast.parse(expression.strip(), mode="eval")
        if sum(1 for _ in ast.walk(tree)) > _MAX_AST_NODES:
            return "Error: Expression is too complex."
        return _evaluate(tree.body)
    except ZeroDivisionError:
        return "Error: Division by zero."
    except (SyntaxError, ValueError, OverflowError, RecursionError):
        return "Error: Invalid, unsupported, or out-of-range arithmetic expression."
