"""
NovaLang Interpreter (Phase 4 – Execution)
Tree-walking interpreter: visits each AST node and executes it
by recursively evaluating children.
"""

from __future__ import annotations

from .ast_nodes import (
    Node, Program,
    LetStatement, AssignStatement, IfStatement, WhileStatement,
    FunctionDeclaration, ReturnStatement, ExpressionStatement,
    BinaryExpression, UnaryExpression, LogicalExpression,
    CallExpression, Identifier,
    IntegerLiteral, FloatLiteral, StringLiteral, BooleanLiteral, NullLiteral,
)
from .environment import Environment
from .errors      import RuntimeError_, UndefinedFunctionError, ReturnValue


# ── User-defined function wrapper ──────────────────────────────────────────────

class NovaFunction:
    """
    Represents a user-defined function at runtime.
    Captures its declaration environment (closure).
    """
    def __init__(self, decl: FunctionDeclaration, closure: Environment) -> None:
        self.decl    = decl
        self.closure = closure

    def __repr__(self) -> str:
        return f"<fn {self.decl.name}/{len(self.decl.params)}>"


# ── Interpreter ────────────────────────────────────────────────────────────────

class Interpreter:
    """
    Evaluates a NovaLang AST produced by the Parser.

    Parameters
    ----------
    source_lines : list[str]
        Original source split by line, forwarded to error messages.
    """

    def __init__(self, source_lines: list[str] | None = None) -> None:
        self._source_lines = source_lines or []
        self._globals      = Environment()
        self._env          = self._globals
        self._register_builtins()

    # ── Builtin functions ──────────────────────────────────────────────────────

    def _register_builtins(self) -> None:
        builtins: dict[str, object] = {
            "print":  self._builtin_print,
            "input":  self._builtin_input,
            "len":    self._builtin_len,
            "type":   self._builtin_type,
            "int":    self._builtin_int,
            "float":  self._builtin_float,
            "str":    self._builtin_str,
            "bool":   self._builtin_bool,
        }
        for name, fn in builtins.items():
            self._globals.set(name, fn)

    # ── Public API ─────────────────────────────────────────────────────────────

    def interpret(self, program: Program) -> object:
        """Execute the full program and return the last evaluated value."""
        result: object = None
        for stmt in program.body:
            result = self._execute(stmt)
        return result

    def evaluate(self, source: str) -> object:
        """Convenience: lex, parse, and interpret *source* in one call."""
        from .lexer   import Lexer
        from .parser  import Parser

        lines  = source.splitlines()
        tokens = Lexer(source).tokenize()
        ast    = Parser(tokens, lines).parse()
        return self.interpret(ast)

    # ── Statement dispatch ─────────────────────────────────────────────────────

    def _execute(self, node: Node) -> object:
        """Dispatch to the correct _exec_* method for *node*."""
        method = f"_exec_{type(node).__name__}"
        handler = getattr(self, method, None)
        if handler is None:
            raise RuntimeError_(f"Unknown AST node: {type(node).__name__}")
        return handler(node)

    def _exec_Program(self, node: Program) -> object:
        result: object = None
        for stmt in node.body:
            result = self._execute(stmt)
        return result

    def _exec_LetStatement(self, node: LetStatement) -> None:
        value = self._eval(node.value)
        self._env.set(node.name, value)

    def _exec_AssignStatement(self, node: AssignStatement) -> None:
        value = self._eval(node.value)
        self._env.assign(node.name, value, line=node.line, column=node.column)

    def _exec_FunctionDeclaration(self, node: FunctionDeclaration) -> None:
        fn = NovaFunction(node, self._env)
        self._env.set(node.name, fn)

    def _exec_IfStatement(self, node: IfStatement) -> object:
        condition = self._eval(node.condition)
        if self._is_truthy(condition):
            return self._exec_block(node.then_body)
        elif node.else_body is not None:
            return self._exec_block(node.else_body)
        return None

    def _exec_WhileStatement(self, node: WhileStatement) -> None:
        while self._is_truthy(self._eval(node.condition)):
            self._exec_block(node.body)

    def _exec_ReturnStatement(self, node: ReturnStatement) -> None:
        value = self._eval(node.value) if node.value is not None else None
        raise ReturnValue(value)

    def _exec_ExpressionStatement(self, node: ExpressionStatement) -> object:
        return self._eval(node.expression)

    def _exec_block(self, stmts: list[Node]) -> object:
        outer = self._env
        self._env = Environment(parent=outer)
        result: object = None
        try:
            for stmt in stmts:
                result = self._execute(stmt)
        finally:
            self._env = outer
        return result

    # ── Expression evaluator ───────────────────────────────────────────────────

    def _eval(self, node: Node) -> object:
        method = f"_eval_{type(node).__name__}"
        handler = getattr(self, method, None)
        if handler is None:
            raise RuntimeError_(f"Cannot evaluate AST node: {type(node).__name__}")
        return handler(node)

    # literals

    def _eval_IntegerLiteral(self, node: IntegerLiteral) -> int:
        return node.value

    def _eval_FloatLiteral(self, node: FloatLiteral) -> float:
        return node.value

    def _eval_StringLiteral(self, node: StringLiteral) -> str:
        return node.value

    def _eval_BooleanLiteral(self, node: BooleanLiteral) -> bool:
        return node.value

    def _eval_NullLiteral(self, node: NullLiteral) -> None:
        return None

    # identifiers

    def _eval_Identifier(self, node: Identifier) -> object:
        return self._env.get(node.name, line=node.line, column=node.column)

    # operators

    def _eval_UnaryExpression(self, node: UnaryExpression) -> object:
        val = self._eval(node.operand)
        if node.operator == "-":
            if not isinstance(val, (int, float)):
                self._runtime_error(node, f"Unary '-' requires a number, got {type(val).__name__}")
            return -val
        if node.operator == "not":
            return not self._is_truthy(val)
        self._runtime_error(node, f"Unknown unary operator: {node.operator}")

    def _eval_BinaryExpression(self, node: BinaryExpression) -> object:
        left  = self._eval(node.left)
        right = self._eval(node.right)
        op    = node.operator

        try:
            match op:
                case "+":
                    if isinstance(left, str) or isinstance(right, str):
                        return self._nova_str(left) + self._nova_str(right)
                    return left + right  # type: ignore[operator]
                case "-":  return left - right   # type: ignore[operator]
                case "*":  return left * right   # type: ignore[operator]
                case "/":
                    if right == 0:
                        self._runtime_error(node, "Division by zero")
                    return left / right           # type: ignore[operator]
                case "%":
                    if right == 0:
                        self._runtime_error(node, "Modulo by zero")
                    return left % right           # type: ignore[operator]
                case "==": return left == right
                case "!=": return left != right
                case "<":  return left < right    # type: ignore[operator]
                case ">":  return left > right    # type: ignore[operator]
                case "<=": return left <= right   # type: ignore[operator]
                case ">=": return left >= right   # type: ignore[operator]
        except TypeError as exc:
            self._runtime_error(
                node,
                f"Type error in '{op}': cannot operate on "
                f"{type(left).__name__} and {type(right).__name__}",
            )

        self._runtime_error(node, f"Unknown binary operator: {op}")

    def _eval_LogicalExpression(self, node: LogicalExpression) -> object:
        left = self._eval(node.left)
        if node.operator == "or":
            return left if self._is_truthy(left) else self._eval(node.right)
        if node.operator == "and":
            return self._eval(node.right) if self._is_truthy(left) else left
        self._runtime_error(node, f"Unknown logical operator: {node.operator}")

    def _eval_CallExpression(self, node: CallExpression) -> object:
        callee = self._env.get(node.callee, line=node.line, column=node.column)

        args = [self._eval(arg) for arg in node.arguments]

        # Builtin (Python callable)
        if callable(callee) and not isinstance(callee, NovaFunction):
            try:
                return callee(*args)
            except TypeError as exc:
                self._runtime_error(node, str(exc))

        # User-defined NovaLang function
        if isinstance(callee, NovaFunction):
            return self._call_nova_function(callee, args, node)

        self._runtime_error(node, f"'{node.callee}' is not callable")

    def _call_nova_function(
        self, fn: NovaFunction, args: list[object], call_node: Node
    ) -> object:
        if len(args) != len(fn.decl.params):
            self._runtime_error(
                call_node,
                f"Function '{fn.decl.name}' expects {len(fn.decl.params)} "
                f"argument(s) but got {len(args)}",
            )

        # Create a new scope rooted at the closure
        call_env = Environment(parent=fn.closure)
        for param, arg in zip(fn.decl.params, args):
            call_env.set(param, arg)

        outer     = self._env
        self._env = call_env
        try:
            for stmt in fn.decl.body:
                self._execute(stmt)
        except ReturnValue as ret:
            return ret.value
        finally:
            self._env = outer

        return None

    # ── Helpers ────────────────────────────────────────────────────────────────

    @staticmethod
    def _is_truthy(value: object) -> bool:
        if value is None:
            return False
        if isinstance(value, bool):
            return value
        if isinstance(value, (int, float)):
            return value != 0
        if isinstance(value, str):
            return len(value) > 0
        return True

    @staticmethod
    def _nova_str(value: object) -> str:
        if value is None:
            return "null"
        if isinstance(value, bool):
            return "true" if value else "false"
        return str(value)

    def _runtime_error(self, node: Node, msg: str) -> None:
        line    = getattr(node, "line",   None)
        column  = getattr(node, "column", None)
        src     = ""
        if line and line - 1 < len(self._source_lines):
            src = self._source_lines[line - 1]
        raise RuntimeError_(msg, line=line, column=column, source_line=src)

    # ── Built-in implementations ───────────────────────────────────────────────

    @staticmethod
    def _builtin_print(*args: object) -> None:
        print(*[Interpreter._nova_str(a) for a in args])

    @staticmethod
    def _builtin_input(*args: object) -> str:
        prompt = Interpreter._nova_str(args[0]) if args else ""
        return input(prompt)

    @staticmethod
    def _builtin_len(value: object) -> int:
        if isinstance(value, (str, list)):
            return len(value)
        raise RuntimeError_(f"len() not supported for {type(value).__name__}")

    @staticmethod
    def _builtin_type(value: object) -> str:
        if value is None:     return "null"
        if isinstance(value, bool):  return "boolean"
        if isinstance(value, int):   return "integer"
        if isinstance(value, float): return "float"
        if isinstance(value, str):   return "string"
        if isinstance(value, NovaFunction): return "function"
        return "unknown"

    @staticmethod
    def _builtin_int(value: object) -> int:
        try:
            return int(value)  # type: ignore[arg-type]
        except (ValueError, TypeError):
            raise RuntimeError_(f"Cannot convert {value!r} to integer")

    @staticmethod
    def _builtin_float(value: object) -> float:
        try:
            return float(value)  # type: ignore[arg-type]
        except (ValueError, TypeError):
            raise RuntimeError_(f"Cannot convert {value!r} to float")

    @staticmethod
    def _builtin_str(value: object) -> str:
        return Interpreter._nova_str(value)

    @staticmethod
    def _builtin_bool(value: object) -> bool:
        return Interpreter._is_truthy(value)
