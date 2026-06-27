"""
NovaLang Lexer (Phase 1 – Lexical Analysis)
Converts raw source text into a flat list of Token objects.
"""

from __future__ import annotations

from .tokens import Token, TokenType, KEYWORDS
from .errors  import LexError


class Lexer:
    """
    Tokenises a NovaLang source string.

    Usage
    -----
    >>> lexer = Lexer('let x = 42;')
    >>> tokens = lexer.tokenize()
    """

    def __init__(self, source: str, filename: str = "<input>") -> None:
        self._source   = source
        self._filename = filename
        self._lines    = source.splitlines() or [""]

        self._pos    = 0          # current character index
        self._line   = 1          # 1-based line counter
        self._column = 1          # 1-based column counter
        self._tokens: list[Token] = []

    # ── Public API ─────────────────────────────────────────────────────────────

    def tokenize(self) -> list[Token]:
        """Return the complete token list, including a trailing EOF."""
        while not self._at_end():
            self._skip_whitespace_and_comments()
            if self._at_end():
                break
            self._scan_token()

        self._tokens.append(Token(TokenType.EOF, None, self._line, self._column))
        return self._tokens

    # ── Character-level helpers ────────────────────────────────────────────────

    def _at_end(self) -> bool:
        return self._pos >= len(self._source)

    def _peek(self, offset: int = 0) -> str:
        idx = self._pos + offset
        if idx >= len(self._source):
            return "\0"
        return self._source[idx]

    def _advance(self) -> str:
        ch = self._source[self._pos]
        self._pos += 1
        if ch == "\n":
            self._line  += 1
            self._column = 1
        else:
            self._column += 1
        return ch

    def _match(self, expected: str) -> bool:
        """Consume the next character only if it matches *expected*."""
        if self._at_end() or self._source[self._pos] != expected:
            return False
        self._advance()
        return True

    def _current_source_line(self) -> str:
        idx = self._line - 1
        return self._lines[idx] if idx < len(self._lines) else ""

    def _add(self, type_: TokenType, value: object = None) -> None:
        self._tokens.append(Token(type_, value, self._line, self._column))

    # ── Whitespace / comment skipping ─────────────────────────────────────────

    def _skip_whitespace_and_comments(self) -> None:
        while not self._at_end():
            ch = self._peek()
            if ch in " \t\r\n":
                self._advance()
            elif ch == "/" and self._peek(1) == "/":   # // line comment
                while not self._at_end() and self._peek() != "\n":
                    self._advance()
            else:
                break

    # ── Main dispatch ──────────────────────────────────────────────────────────

    def _scan_token(self) -> None:
        start_line   = self._line
        start_column = self._column
        ch = self._advance()

        match ch:
            # single-character tokens
            case "+": self._add(TokenType.PLUS)
            case "-": self._add(TokenType.MINUS)
            case "*": self._add(TokenType.STAR)
            case "/": self._add(TokenType.SLASH)
            case "%": self._add(TokenType.PERCENT)
            case "(": self._add(TokenType.LPAREN)
            case ")": self._add(TokenType.RPAREN)
            case "{": self._add(TokenType.LBRACE)
            case "}": self._add(TokenType.RBRACE)
            case "[": self._add(TokenType.LBRACKET)
            case "]": self._add(TokenType.RBRACKET)
            case ",": self._add(TokenType.COMMA)
            case ";": self._add(TokenType.SEMICOLON)
            case ".": self._add(TokenType.DOT)
            case ":": self._add(TokenType.COLON)

            # one-or-two character tokens
            case "=":
                self._add(TokenType.EQ if self._match("=") else TokenType.ASSIGN)
            case "!":
                if self._match("="):
                    self._add(TokenType.NEQ)
                else:
                    self._lex_error(start_line, start_column,
                                    "Expected '=' after '!' to form '!='")
            case "<":
                self._add(TokenType.LTE if self._match("=") else TokenType.LT)
            case ">":
                self._add(TokenType.GTE if self._match("=") else TokenType.GT)

            # string literals
            case '"' | "'":
                self._scan_string(ch, start_line, start_column)

            # numbers
            case _ if ch.isdigit():
                self._scan_number(ch, start_line, start_column)

            # identifiers / keywords
            case _ if ch.isalpha() or ch == "_":
                self._scan_identifier(ch, start_line, start_column)

            case _:
                self._lex_error(start_line, start_column,
                                f"Unexpected character: {ch!r}")

    # ── Scanners for multi-character lexemes ───────────────────────────────────

    def _scan_string(self, quote: str, line: int, col: int) -> None:
        """Scan a quoted string literal (supports escape sequences)."""
        chars: list[str] = []
        while not self._at_end() and self._peek() != quote:
            ch = self._advance()
            if ch == "\\":
                esc = self._advance()
                match esc:
                    case "n":  chars.append("\n")
                    case "t":  chars.append("\t")
                    case "r":  chars.append("\r")
                    case '"':  chars.append('"')
                    case "'":  chars.append("'")
                    case "\\": chars.append("\\")
                    case _:
                        chars.append("\\" + esc)
            else:
                chars.append(ch)

        if self._at_end():
            self._lex_error(line, col, "Unterminated string literal")

        self._advance()  # closing quote
        self._tokens.append(
            Token(TokenType.STRING, "".join(chars), line, col)
        )

    def _scan_number(self, first: str, line: int, col: int) -> None:
        """Scan an integer or float literal."""
        digits = [first]
        while not self._at_end() and self._peek().isdigit():
            digits.append(self._advance())

        is_float = False
        if self._peek() == "." and self._peek(1).isdigit():
            is_float = True
            digits.append(self._advance())   # '.'
            while not self._at_end() and self._peek().isdigit():
                digits.append(self._advance())

        raw = "".join(digits)
        value: int | float = float(raw) if is_float else int(raw)
        ttype = TokenType.FLOAT if is_float else TokenType.INTEGER
        self._tokens.append(Token(ttype, value, line, col))

    def _scan_identifier(self, first: str, line: int, col: int) -> None:
        """Scan an identifier and check whether it's a keyword."""
        chars = [first]
        while not self._at_end() and (self._peek().isalnum() or self._peek() == "_"):
            chars.append(self._advance())

        name  = "".join(chars)
        ttype = KEYWORDS.get(name, TokenType.IDENTIFIER)
        self._tokens.append(Token(ttype, name, line, col))

    # ── Error helper ───────────────────────────────────────────────────────────

    def _lex_error(self, line: int, col: int, msg: str) -> None:
        src_line = self._lines[line - 1] if line - 1 < len(self._lines) else ""
        raise LexError(msg, line=line, column=col, source_line=src_line)
