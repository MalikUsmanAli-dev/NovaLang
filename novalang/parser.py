"""
NovaLang Parser (Phase 2 – Syntax Analysis)
Converts a flat token list into an Abstract Syntax Tree via
a hand-written recursive-descent algorithm.

Grammar (simplified BNF)
────────────────────────
program         → statement* EOF
statement       → letStmt | assignStmt | ifStmt | whileStmt
                | fnDecl | returnStmt | exprStmt
letStmt         → "let" IDENTIFIER "=" expression ";"
assignStmt      → IDENTIFIER "=" expression ";"
ifStmt          → "if" expression block ( "else" block )?
whileStmt       → "while" expression block
fnDecl          → "fn" IDENTIFIER "(" params? ")" block
returnStmt      → "return" expression? ";"
exprStmt        → expression ";"
block           → "{" statement* "}"
expression      → logicalOr
logicalOr       → logicalAnd ( "or" logicalAnd )*
logicalAnd      → equality ( "and" equality )*
equality        → comparison ( ("==" | "!=") comparison )*
comparison      → term ( ("<" | ">" | "<=" | ">=") term )*
term            → factor ( ("+" | "-") factor )*
factor          → unary ( ("*" | "/" | "%") unary )*
unary           → ("-" | "not") unary | call
call            → primary ( "(" args? ")" )*
primary         → INTEGER | FLOAT | STRING | "true" | "false"
                | "null" | IDENTIFIER | "(" expression ")"
"""

from __future__ import annotations

from .tokens    import Token, TokenType
from .ast_nodes import (
    Node, Program,
    LetStatement, AssignStatement, IfStatement, WhileStatement,
    FunctionDeclaration, ReturnStatement, ExpressionStatement,
    BinaryExpression, UnaryExpression, LogicalExpression,
    CallExpression, Identifier,
    IntegerLiteral, FloatLiteral, StringLiteral, BooleanLiteral, NullLiteral,
)
from .errors import ParseError


class Parser:
    """
    Recursive-descent parser.

    Parameters
    ----------
    tokens : list[Token]
        Token stream produced by the Lexer (including trailing EOF).
    source_lines : list[str]
        Original source split by line, used for error messages.
    """

    def __init__(self, tokens: list[Token], source_lines: list[str] | None = None) -> None:
        self._tokens       = tokens
        self._pos          = 0
        self._source_lines = source_lines or []

    # ── Public API ─────────────────────────────────────────────────────────────

    def parse(self) -> Program:
        """Parse the full token stream and return the root AST node."""
        body: list[Node] = []
        while not self._at_end():
            body.append(self._statement())
        return Program(body=body)

    # ── Navigation helpers ─────────────────────────────────────────────────────

    def _at_end(self) -> bool:
        return self._peek().type == TokenType.EOF

    def _peek(self, offset: int = 0) -> Token:
        idx = self._pos + offset
        if idx >= len(self._tokens):
            return self._tokens[-1]  # EOF
        return self._tokens[idx]

    def _advance(self) -> Token:
        tok = self._tokens[self._pos]
        if not self._at_end():
            self._pos += 1
        return tok

    def _check(self, *types: TokenType) -> bool:
        return self._peek().type in types

    def _match(self, *types: TokenType) -> Token | None:
        if self._check(*types):
            return self._advance()
        return None

    def _expect(self, type_: TokenType, msg: str) -> Token:
        if self._check(type_):
            return self._advance()
        tok = self._peek()
        raise self._error(tok, msg)

    def _error(self, tok: Token, msg: str) -> ParseError:
        src = self._source_lines[tok.line - 1] if tok.line - 1 < len(self._source_lines) else ""
        return ParseError(msg, line=tok.line, column=tok.column, source_line=src)

    def _loc(self) -> dict:
        tok = self._peek()
        return {"line": tok.line, "column": tok.column}

    # ── Statement parsing ──────────────────────────────────────────────────────

    def _statement(self) -> Node:
        tok = self._peek()

        if tok.type == TokenType.LET:
            return self._let_statement()
        if tok.type == TokenType.FN:
            return self._fn_declaration()
        if tok.type == TokenType.IF:
            return self._if_statement()
        if tok.type == TokenType.WHILE:
            return self._while_statement()
        if tok.type == TokenType.RETURN:
            return self._return_statement()

        # Could be an assignment or a bare expression statement
        return self._assignment_or_expr_statement()

    def _let_statement(self) -> LetStatement:
        tok = self._advance()   # consume 'let'
        name_tok = self._expect(TokenType.IDENTIFIER, "Expected variable name after 'let'")
        self._expect(TokenType.ASSIGN, f"Expected '=' after variable name '{name_tok.value}'")
        value = self._expression()
        self._expect(TokenType.SEMICOLON, "Expected ';' after let statement")
        return LetStatement(name=name_tok.value, value=value, **self._loc_of(tok))

    def _fn_declaration(self) -> FunctionDeclaration:
        tok = self._advance()   # consume 'fn'
        name_tok = self._expect(TokenType.IDENTIFIER, "Expected function name after 'fn'")
        self._expect(TokenType.LPAREN, f"Expected '(' after function name '{name_tok.value}'")

        params: list[str] = []
        if not self._check(TokenType.RPAREN):
            params.append(self._expect(TokenType.IDENTIFIER, "Expected parameter name").value)  # type: ignore[arg-type]
            while self._match(TokenType.COMMA):
                params.append(self._expect(TokenType.IDENTIFIER, "Expected parameter name").value)  # type: ignore[arg-type]

        self._expect(TokenType.RPAREN, "Expected ')' after parameters")
        body = self._block()
        return FunctionDeclaration(name=name_tok.value, params=params, body=body, **self._loc_of(tok))

    def _if_statement(self) -> IfStatement:
        tok = self._advance()   # consume 'if'
        condition = self._expression()
        then_body = self._block()

        else_body = None
        if self._match(TokenType.ELSE):
            if self._check(TokenType.IF):
                # else-if chaining
                else_body = [self._if_statement()]
            else:
                else_body = self._block()

        return IfStatement(condition=condition, then_body=then_body,
                           else_body=else_body, **self._loc_of(tok))

    def _while_statement(self) -> WhileStatement:
        tok = self._advance()   # consume 'while'
        condition = self._expression()
        body = self._block()
        return WhileStatement(condition=condition, body=body, **self._loc_of(tok))

    def _return_statement(self) -> ReturnStatement:
        tok = self._advance()   # consume 'return'
        value = None
        if not self._check(TokenType.SEMICOLON):
            value = self._expression()
        self._expect(TokenType.SEMICOLON, "Expected ';' after return statement")
        return ReturnStatement(value=value, **self._loc_of(tok))

    def _assignment_or_expr_statement(self) -> Node:
        """
        Handles:  identifier = expr ;   (assignment)
              and  expr ;               (expression statement)
        """
        # Peek two tokens ahead to detect assignment
        if (self._peek().type == TokenType.IDENTIFIER
                and self._peek(1).type == TokenType.ASSIGN):
            tok      = self._advance()              # name
            self._advance()                         # '='
            value    = self._expression()
            self._expect(TokenType.SEMICOLON, "Expected ';' after assignment")
            return AssignStatement(name=tok.value, value=value, **self._loc_of(tok))  # type: ignore[arg-type]

        # Otherwise treat as expression statement
        loc  = self._loc()
        expr = self._expression()
        self._expect(TokenType.SEMICOLON, "Expected ';' after expression")
        return ExpressionStatement(expression=expr, **loc)

    def _block(self) -> list[Node]:
        self._expect(TokenType.LBRACE, "Expected '{' to start block")
        stmts: list[Node] = []
        while not self._check(TokenType.RBRACE) and not self._at_end():
            stmts.append(self._statement())
        self._expect(TokenType.RBRACE, "Expected '}' to close block")
        return stmts

    # ── Expression parsing (Pratt / precedence climbing) ──────────────────────

    def _expression(self) -> Node:
        return self._logical_or()

    def _logical_or(self) -> Node:
        left = self._logical_and()
        while tok := self._match(TokenType.OR):
            right = self._logical_and()
            left  = LogicalExpression(operator="or", left=left, right=right,
                                      **self._loc_of(tok))
        return left

    def _logical_and(self) -> Node:
        left = self._equality()
        while tok := self._match(TokenType.AND):
            right = self._equality()
            left  = LogicalExpression(operator="and", left=left, right=right,
                                      **self._loc_of(tok))
        return left

    def _equality(self) -> Node:
        left = self._comparison()
        while self._check(TokenType.EQ, TokenType.NEQ):
            tok   = self._advance()
            right = self._comparison()
            left  = BinaryExpression(operator=self._op(tok), left=left, right=right,
                                     **self._loc_of(tok))
        return left

    def _comparison(self) -> Node:
        left = self._term()
        while self._check(TokenType.LT, TokenType.GT, TokenType.LTE, TokenType.GTE):
            tok   = self._advance()
            right = self._term()
            left  = BinaryExpression(operator=self._op(tok), left=left, right=right,
                                     **self._loc_of(tok))
        return left

    def _term(self) -> Node:
        left = self._factor()
        while self._check(TokenType.PLUS, TokenType.MINUS):
            tok   = self._advance()
            right = self._factor()
            left  = BinaryExpression(operator=self._op(tok), left=left, right=right,
                                     **self._loc_of(tok))
        return left

    def _factor(self) -> Node:
        left = self._unary()
        while self._check(TokenType.STAR, TokenType.SLASH, TokenType.PERCENT):
            tok   = self._advance()
            right = self._unary()
            left  = BinaryExpression(operator=self._op(tok), left=left, right=right,
                                     **self._loc_of(tok))
        return left

    def _unary(self) -> Node:
        if self._check(TokenType.MINUS):
            tok = self._advance()
            operand = self._unary()
            return UnaryExpression(operator="-", operand=operand, **self._loc_of(tok))
        if self._check(TokenType.NOT):
            tok = self._advance()
            operand = self._unary()
            return UnaryExpression(operator="not", operand=operand, **self._loc_of(tok))
        return self._call()

    def _call(self) -> Node:
        expr = self._primary()
        while self._check(TokenType.LPAREN):
            if not isinstance(expr, Identifier):
                raise self._error(self._peek(), "Only identifiers can be called")
            tok = self._advance()    # '('
            args: list[Node] = []
            if not self._check(TokenType.RPAREN):
                args.append(self._expression())
                while self._match(TokenType.COMMA):
                    args.append(self._expression())
            self._expect(TokenType.RPAREN, "Expected ')' after arguments")
            expr = CallExpression(callee=expr.name, arguments=args, **self._loc_of(tok))
        return expr

    def _primary(self) -> Node:
        tok = self._peek()

        if tok.type == TokenType.INTEGER:
            self._advance()
            return IntegerLiteral(value=tok.value, **self._loc_of(tok))

        if tok.type == TokenType.FLOAT:
            self._advance()
            return FloatLiteral(value=tok.value, **self._loc_of(tok))

        if tok.type == TokenType.STRING:
            self._advance()
            return StringLiteral(value=tok.value, **self._loc_of(tok))

        if tok.type == TokenType.TRUE:
            self._advance()
            return BooleanLiteral(value=True, **self._loc_of(tok))

        if tok.type == TokenType.FALSE:
            self._advance()
            return BooleanLiteral(value=False, **self._loc_of(tok))

        if tok.type == TokenType.NULL:
            self._advance()
            return NullLiteral(**self._loc_of(tok))

        if tok.type == TokenType.IDENTIFIER:
            self._advance()
            return Identifier(name=tok.value, **self._loc_of(tok))

        if tok.type == TokenType.LPAREN:
            self._advance()
            expr = self._expression()
            self._expect(TokenType.RPAREN, "Expected ')' after grouped expression")
            return expr

        raise self._error(tok, f"Unexpected token: {tok.type.name!r} ({tok.value!r})")

    # ── Utility ────────────────────────────────────────────────────────────────

    # operator token type → symbol string
    _OP_SYMBOLS: "dict[TokenType, str]" = {}   # populated after class body

    @classmethod
    def _op(cls, tok: "Token") -> str:
        return cls._OP_SYMBOLS.get(tok.type, str(tok.value) if tok.value else "")

    @staticmethod
    def _loc_of(tok: "Token") -> dict:
        return {"line": tok.line, "column": tok.column}


# Populate the operator symbol map now that TokenType is imported
Parser._OP_SYMBOLS = {
    TokenType.PLUS:    "+",
    TokenType.MINUS:   "-",
    TokenType.STAR:    "*",
    TokenType.SLASH:   "/",
    TokenType.PERCENT: "%",
    TokenType.EQ:      "==",
    TokenType.NEQ:     "!=",
    TokenType.LT:      "<",
    TokenType.GT:      ">",
    TokenType.LTE:     "<=",
    TokenType.GTE:     ">=",
    TokenType.AND:     "and",
    TokenType.OR:      "or",
    TokenType.NOT:     "not",
}
