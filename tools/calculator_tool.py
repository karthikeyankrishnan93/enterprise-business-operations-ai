import ast
import logging
import operator
from typing import Callable

logger = logging.getLogger(__name__)

OPERATORS: dict[type, Callable] = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.FloorDiv: operator.floordiv,
    ast.Mod: operator.mod,
    ast.Pow: operator.pow,
    ast.USub: operator.neg,
    ast.UAdd: operator.pos,
}

def _evaluate_node(node: ast.AST) -> float | int:
    """Evaluate only approved mathematical operations."""

    if isinstance(node, ast.Constant):
        if isinstance(node.value, bool) or not isinstance(
            node.value, (int, float)
        ):
            raise ValueError("Only numeric values are allowed.")

        return node.value

    if isinstance(node, ast.BinOp):
        operation = OPERATORS.get(type(node.op))

        if operation is None:
            raise ValueError("Unsupported mathematical operator.")

        left = _evaluate_node(node.left)
        right = _evaluate_node(node.right)

        if isinstance(node.op, ast.Pow) and abs(right) > 10:
            raise ValueError("Exponent is too large.")

        result = operation(left, right)

        if abs(result) > 1e100:
            raise ValueError("Calculation result is too large.")

        return result

    if isinstance(node, ast.UnaryOp):
        operation = OPERATORS.get(type(node.op))

        if operation is None:
            raise ValueError("Unsupported unary operator.")

        return operation(_evaluate_node(node.operand))

    raise ValueError("Invalid mathematical expression.")

def calculate(expression: str) -> float | int:
    """Safely calculate a mathematical expression."""

    if not isinstance(expression, str) or not expression.strip():
        raise ValueError("Expression must not be empty.")

    if len(expression) > 200:
        raise ValueError("Expression is too long.")

    try:
        syntax_tree = ast.parse(expression.strip(), mode="eval")
        result = _evaluate_node(syntax_tree.body)

        logger.info("Calculation completed successfully.")
        return result

    except (SyntaxError, ZeroDivisionError, OverflowError) as exc:
        logger.warning("Invalid calculation expression.")
        raise ValueError("Unable to calculate the expression.") from exc

    except ValueError:
        logger.warning("Calculation rejected.")
        raise