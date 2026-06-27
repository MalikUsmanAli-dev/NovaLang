"""
NovaLang AST Node Definitions
Uses simple classes (no dataclasses inheritance) to avoid field ordering issues.
"""

from __future__ import annotations
from typing import Any


class Node:
    """Base AST node."""
    def __init__(self, line: int = 0, column: int = 0):
        self.line   = line
        self.column = column


class Program(Node):
    def __init__(self, body: list, line=0, column=0):
        super().__init__(line, column)
        self.body = body


class LetStatement(Node):
    def __init__(self, name: str, value: Any, line=0, column=0):
        super().__init__(line, column)
        self.name  = name
        self.value = value


class AssignStatement(Node):
    def __init__(self, name: str, value: Any, line=0, column=0):
        super().__init__(line, column)
        self.name  = name
        self.value = value


class IfStatement(Node):
    def __init__(self, condition, then_body, else_body, line=0, column=0):
        super().__init__(line, column)
        self.condition = condition
        self.then_body = then_body
        self.else_body = else_body


class WhileStatement(Node):
    def __init__(self, condition, body, line=0, column=0):
        super().__init__(line, column)
        self.condition = condition
        self.body      = body


class FunctionDeclaration(Node):
    def __init__(self, name: str, params: list, body: list, line=0, column=0):
        super().__init__(line, column)
        self.name   = name
        self.params = params
        self.body   = body


class ReturnStatement(Node):
    def __init__(self, value=None, line=0, column=0):
        super().__init__(line, column)
        self.value = value


class ExpressionStatement(Node):
    def __init__(self, expression, line=0, column=0):
        super().__init__(line, column)
        self.expression = expression


class BlockStatement(Node):
    def __init__(self, body: list, line=0, column=0):
        super().__init__(line, column)
        self.body = body


class BinaryExpression(Node):
    def __init__(self, operator: str, left, right, line=0, column=0):
        super().__init__(line, column)
        self.operator = operator
        self.left     = left
        self.right    = right


class UnaryExpression(Node):
    def __init__(self, operator: str, operand, line=0, column=0):
        super().__init__(line, column)
        self.operator = operator
        self.operand  = operand


class LogicalExpression(Node):
    def __init__(self, operator: str, left, right, line=0, column=0):
        super().__init__(line, column)
        self.operator = operator
        self.left     = left
        self.right    = right


class CallExpression(Node):
    def __init__(self, callee: str, arguments: list, line=0, column=0):
        super().__init__(line, column)
        self.callee    = callee
        self.arguments = arguments


class Identifier(Node):
    def __init__(self, name: str, line=0, column=0):
        super().__init__(line, column)
        self.name = name


class IntegerLiteral(Node):
    def __init__(self, value: int, line=0, column=0):
        super().__init__(line, column)
        self.value = value


class FloatLiteral(Node):
    def __init__(self, value: float, line=0, column=0):
        super().__init__(line, column)
        self.value = value


class StringLiteral(Node):
    def __init__(self, value: str, line=0, column=0):
        super().__init__(line, column)
        self.value = value


class BooleanLiteral(Node):
    def __init__(self, value: bool, line=0, column=0):
        super().__init__(line, column)
        self.value = value


class NullLiteral(Node):
    def __init__(self, value=None, line=0, column=0):
        super().__init__(line, column)
        self.value = None
