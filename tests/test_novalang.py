"""
NovaLang Test Suite
Run with:  python -m pytest tests/ -v --tb=short
"""

import pytest
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from novalang.lexer       import Lexer
from novalang.parser      import Parser
from novalang.interpreter import Interpreter
from novalang.tokens      import TokenType
from novalang.errors      import (
    LexError, ParseError, RuntimeError_,
    UndefinedVariableError,
)


# ═══════════════════════════════════════════════════════════════════════════════
# Helpers
# ═══════════════════════════════════════════════════════════════════════════════

def lex(src: str):
    return Lexer(src).tokenize()

def parse(src: str):
    tokens = lex(src)
    return Parser(tokens, src.splitlines()).parse()

def run(src: str):
    """Execute source and return the last evaluated value."""
    lines  = src.splitlines()
    tokens = Lexer(src).tokenize()
    ast    = Parser(tokens, lines).parse()
    interp = Interpreter(lines)
    return interp.interpret(ast)

def run_expr(src: str):
    """Wrap in an expression statement and return the value."""
    return run(src + ";")


# ═══════════════════════════════════════════════════════════════════════════════
# LEXER TESTS
# ═══════════════════════════════════════════════════════════════════════════════

class TestLexer:

    def test_integer_token(self):
        tokens = lex("42")
        assert tokens[0].type  == TokenType.INTEGER
        assert tokens[0].value == 42

    def test_float_token(self):
        tokens = lex("3.14")
        assert tokens[0].type  == TokenType.FLOAT
        assert tokens[0].value == pytest.approx(3.14)

    def test_string_token(self):
        tokens = lex('"hello"')
        assert tokens[0].type  == TokenType.STRING
        assert tokens[0].value == "hello"

    def test_string_single_quote(self):
        tokens = lex("'world'")
        assert tokens[0].type  == TokenType.STRING
        assert tokens[0].value == "world"

    def test_boolean_true(self):
        tokens = lex("true")
        assert tokens[0].type == TokenType.TRUE

    def test_boolean_false(self):
        tokens = lex("false")
        assert tokens[0].type == TokenType.FALSE

    def test_null_token(self):
        tokens = lex("null")
        assert tokens[0].type == TokenType.NULL

    def test_keywords(self):
        for kw, ttype in [
            ("let", TokenType.LET),
            ("fn",  TokenType.FN),
            ("if",  TokenType.IF),
            ("else", TokenType.ELSE),
            ("while", TokenType.WHILE),
            ("return", TokenType.RETURN),
        ]:
            assert lex(kw)[0].type == ttype

    def test_operators(self):
        ops = {
            "+": TokenType.PLUS,
            "-": TokenType.MINUS,
            "*": TokenType.STAR,
            "/": TokenType.SLASH,
            "%": TokenType.PERCENT,
            "==": TokenType.EQ,
            "!=": TokenType.NEQ,
            "<":  TokenType.LT,
            ">":  TokenType.GT,
            "<=": TokenType.LTE,
            ">=": TokenType.GTE,
            "=":  TokenType.ASSIGN,
        }
        for src, ttype in ops.items():
            assert lex(src)[0].type == ttype, f"Failed for {src!r}"

    def test_comment_skipped(self):
        tokens = lex("// this is a comment\n42")
        assert tokens[0].type  == TokenType.INTEGER
        assert tokens[0].value == 42

    def test_string_escape_sequences(self):
        tokens = lex(r'"hello\nworld"')
        assert tokens[0].value == "hello\nworld"

    def test_source_location(self):
        tokens = lex("let\nx = 5")
        assert tokens[0].line == 1
        assert tokens[1].line == 2   # x is on line 2

    def test_lex_error_unknown_char(self):
        with pytest.raises(LexError):
            lex("let x = @;")

    def test_lex_error_unterminated_string(self):
        with pytest.raises(LexError):
            lex('"hello')

    def test_eof_token(self):
        tokens = lex("")
        assert tokens[-1].type == TokenType.EOF

    def test_full_let_statement(self):
        tokens = lex("let x = 10;")
        types  = [t.type for t in tokens]
        assert types == [
            TokenType.LET,
            TokenType.IDENTIFIER,
            TokenType.ASSIGN,
            TokenType.INTEGER,
            TokenType.SEMICOLON,
            TokenType.EOF,
        ]


# ═══════════════════════════════════════════════════════════════════════════════
# PARSER TESTS
# ═══════════════════════════════════════════════════════════════════════════════

class TestParser:

    def test_let_statement(self):
        from novalang.ast_nodes import LetStatement
        ast = parse("let x = 10;")
        assert isinstance(ast.body[0], LetStatement)
        assert ast.body[0].name == "x"

    def test_assignment_statement(self):
        from novalang.ast_nodes import LetStatement, AssignStatement
        ast = parse("let x = 1; x = 2;")
        assert isinstance(ast.body[1], AssignStatement)

    def test_if_statement(self):
        from novalang.ast_nodes import IfStatement
        ast = parse("if x > 0 { let y = 1; }")
        assert isinstance(ast.body[0], IfStatement)

    def test_if_else_statement(self):
        from novalang.ast_nodes import IfStatement
        ast = parse("if x > 0 { let a = 1; } else { let b = 2; }")
        node = ast.body[0]
        assert isinstance(node, IfStatement)
        assert node.else_body is not None

    def test_while_statement(self):
        from novalang.ast_nodes import WhileStatement
        ast = parse("while x < 10 { x = x + 1; }")
        assert isinstance(ast.body[0], WhileStatement)

    def test_function_declaration(self):
        from novalang.ast_nodes import FunctionDeclaration
        ast = parse("fn add(a, b) { return a + b; }")
        node = ast.body[0]
        assert isinstance(node, FunctionDeclaration)
        assert node.name == "add"
        assert node.params == ["a", "b"]

    def test_function_call_expression(self):
        from novalang.ast_nodes import ExpressionStatement, CallExpression
        ast = parse("greet();")
        stmt = ast.body[0]
        assert isinstance(stmt, ExpressionStatement)
        assert isinstance(stmt.expression, CallExpression)

    def test_binary_expression(self):
        from novalang.ast_nodes import ExpressionStatement, BinaryExpression
        ast = parse("1 + 2;")
        expr = ast.body[0].expression
        assert isinstance(expr, BinaryExpression)
        assert expr.operator == "+"

    def test_operator_precedence(self):
        # 2 + 3 * 4  →  2 + (3 * 4)
        from novalang.ast_nodes import BinaryExpression, IntegerLiteral
        ast  = parse("2 + 3 * 4;")
        root = ast.body[0].expression
        assert isinstance(root, BinaryExpression)
        assert root.operator == "+"
        assert isinstance(root.right, BinaryExpression)
        assert root.right.operator == "*"

    def test_nested_parens(self):
        from novalang.ast_nodes import BinaryExpression
        ast  = parse("(2 + 3) * 4;")
        root = ast.body[0].expression
        assert isinstance(root, BinaryExpression)
        assert root.operator == "*"

    def test_parse_error_missing_semicolon(self):
        with pytest.raises(ParseError):
            parse("let x = 10")

    def test_parse_error_missing_rbrace(self):
        with pytest.raises(ParseError):
            parse("if true { let x = 1;")


# ═══════════════════════════════════════════════════════════════════════════════
# INTERPRETER TESTS
# ═══════════════════════════════════════════════════════════════════════════════

class TestInterpreter:

    # ── Literals ──────────────────────────────────────────────────────────────

    def test_integer_literal(self):
        assert run("42;") == 42

    def test_float_literal(self):
        assert run("3.14;") == pytest.approx(3.14)

    def test_string_literal(self):
        assert run('"hello";') == "hello"

    def test_true_literal(self):
        assert run("true;") is True

    def test_false_literal(self):
        assert run("false;") is False

    def test_null_literal(self):
        assert run("null;") is None

    # ── Arithmetic ────────────────────────────────────────────────────────────

    def test_addition(self):
        assert run("1 + 2;") == 3

    def test_subtraction(self):
        assert run("10 - 3;") == 7

    def test_multiplication(self):
        assert run("4 * 5;") == 20

    def test_division(self):
        assert run("10 / 4;") == pytest.approx(2.5)

    def test_modulo(self):
        assert run("10 % 3;") == 1

    def test_operator_precedence(self):
        assert run("2 + 3 * 4;") == 14

    def test_parentheses_override_precedence(self):
        assert run("(2 + 3) * 4;") == 20

    def test_unary_minus(self):
        assert run("-5;") == -5

    def test_division_by_zero_raises(self):
        with pytest.raises(RuntimeError_):
            run("10 / 0;")

    # ── String concatenation ──────────────────────────────────────────────────

    def test_string_concat(self):
        assert run('"hello" + " world";') == "hello world"

    def test_string_number_concat(self):
        assert run('"value: " + 42;') == "value: 42"

    # ── Variables ─────────────────────────────────────────────────────────────

    def test_let_and_lookup(self):
        assert run("let x = 99; x;") == 99

    def test_reassignment(self):
        assert run("let x = 1; x = 2; x;") == 2

    def test_undefined_variable_raises(self):
        with pytest.raises(UndefinedVariableError):
            run("y;")

    def test_reassign_undeclared_raises(self):
        with pytest.raises(UndefinedVariableError):
            run("z = 5;")

    # ── Comparisons ───────────────────────────────────────────────────────────

    def test_equals(self):
        assert run("5 == 5;") is True
        assert run("5 == 6;") is False

    def test_not_equals(self):
        assert run("5 != 6;") is True

    def test_less_than(self):
        assert run("3 < 5;") is True

    def test_greater_than_or_equal(self):
        assert run("5 >= 5;") is True

    # ── Logical operators ─────────────────────────────────────────────────────

    def test_logical_and_true(self):
        assert run("true and true;") is True

    def test_logical_and_false(self):
        assert run("true and false;") is False

    def test_logical_or_true(self):
        assert run("false or true;") is True

    def test_logical_not(self):
        assert run("not true;") is False

    # ── If / else ─────────────────────────────────────────────────────────────

    def test_if_true_branch(self):
        assert run("let x = 0; if true { x = 1; } x;") == 1

    def test_if_false_takes_else(self):
        assert run("let x = 0; if false { x = 1; } else { x = 2; } x;") == 2

    def test_if_condition_expression(self):
        assert run("let age = 20; let r = 0; if age >= 18 { r = 1; } r;") == 1

    # ── While loops ───────────────────────────────────────────────────────────

    def test_while_loop(self):
        assert run("let i = 0; while i < 5 { i = i + 1; } i;") == 5

    def test_while_skipped_when_false(self):
        assert run("let x = 7; while false { x = 0; } x;") == 7

    # ── Functions ─────────────────────────────────────────────────────────────

    def test_basic_function_call(self):
        assert run("fn double(n) { return n * 2; } double(7);") == 14

    def test_function_with_no_args(self):
        assert run("fn get_ten() { return 10; } get_ten();") == 10

    def test_function_no_return_is_null(self):
        assert run("fn noop() { let x = 1; } noop();") is None

    def test_function_scope_isolation(self):
        # 'x' inside fn should not bleed out
        src = "let x = 100; fn change() { let x = 999; } change(); x;"
        assert run(src) == 100

    def test_multiple_params(self):
        src = "fn add(a, b) { return a + b; } add(3, 4);"
        assert run(src) == 7

    def test_wrong_arg_count_raises(self):
        with pytest.raises(RuntimeError_):
            run("fn f(a, b) { return a + b; } f(1);")

    # ── Recursion ─────────────────────────────────────────────────────────────

    def test_factorial_recursion(self):
        src = """
fn factorial(n) {
    if n <= 1 { return 1; }
    return n * factorial(n - 1);
}
factorial(6);
"""
        assert run(src) == 720

    def test_fibonacci_recursion(self):
        src = """
fn fib(n) {
    if n <= 1 { return n; }
    return fib(n - 1) + fib(n - 2);
}
fib(10);
"""
        assert run(src) == 55

    # ── Builtins ──────────────────────────────────────────────────────────────

    def test_builtin_type_integer(self):
        assert run('type(42);') == "integer"

    def test_builtin_type_string(self):
        assert run('type("hi");') == "string"

    def test_builtin_type_null(self):
        assert run("type(null);") == "null"

    def test_builtin_len_string(self):
        assert run('len("hello");') == 5

    def test_builtin_str(self):
        assert run("str(99);") == "99"

    def test_builtin_int(self):
        assert run('int("42");') == 42

    def test_builtin_bool_truthy(self):
        assert run("bool(1);") is True

    def test_builtin_bool_falsy(self):
        assert run("bool(0);") is False


# ═══════════════════════════════════════════════════════════════════════════════
# EDGE-CASE & ERROR TESTS
# ═══════════════════════════════════════════════════════════════════════════════

class TestEdgeCases:

    def test_nested_function_calls(self):
        src = """
fn square(n) { return n * n; }
fn double(n) { return n * 2; }
double(square(3));
"""
        assert run(src) == 18

    def test_if_else_chain(self):
        src = """
let x = 5;
let label = "unknown";
if x < 0 {
    label = "negative";
} else {
    if x == 0 {
        label = "zero";
    } else {
        label = "positive";
    }
}
label;
"""
        assert run(src) == "positive"

    def test_closure_captures_outer_scope(self):
        src = """
let base = 10;
fn add_base(n) {
    return n + base;
}
add_base(5);
"""
        assert run(src) == 15

    def test_string_escape_newline(self):
        tokens = Lexer(r'"line1\nline2"').tokenize()
        assert "\n" in tokens[0].value

    def test_comments_dont_affect_execution(self):
        src = """
// set x to ten
let x = 10; // inline comment
x;
"""
        assert run(src) == 10

    def test_boolean_coercion_in_while(self):
        src = "let x = 3; while x { x = x - 1; } x;"
        assert run(src) == 0
