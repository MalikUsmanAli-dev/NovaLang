"""
NovaLang Token Definitions
Defines all token types used during lexical analysis.
"""

from enum import Enum, auto


class TokenType(Enum):
    # ── Literals ──────────────────────────────────────────────────────────────
    INTEGER     = auto()
    FLOAT       = auto()
    STRING      = auto()
    TRUE        = auto()
    FALSE       = auto()
    NULL        = auto()

    # ── Identifiers & Keywords ────────────────────────────────────────────────
    IDENTIFIER  = auto()
    LET         = auto()
    FN          = auto()
    IF          = auto()
    ELSE        = auto()
    WHILE       = auto()
    FOR         = auto()
    RETURN      = auto()
    AND         = auto()
    OR          = auto()
    NOT         = auto()

    # ── Arithmetic Operators ──────────────────────────────────────────────────
    PLUS        = auto()
    MINUS       = auto()
    STAR        = auto()
    SLASH       = auto()
    PERCENT     = auto()

    # ── Comparison Operators ──────────────────────────────────────────────────
    EQ          = auto()   # ==
    NEQ         = auto()   # !=
    LT          = auto()   # <
    GT          = auto()   # >
    LTE         = auto()   # <=
    GTE         = auto()   # >=

    # ── Assignment ────────────────────────────────────────────────────────────
    ASSIGN      = auto()   # =

    # ── Punctuation ───────────────────────────────────────────────────────────
    LPAREN      = auto()   # (
    RPAREN      = auto()   # )
    LBRACE      = auto()   # {
    RBRACE      = auto()   # }
    LBRACKET    = auto()   # [
    RBRACKET    = auto()   # ]
    COMMA       = auto()   # ,
    SEMICOLON   = auto()   # ;
    DOT         = auto()   # .
    COLON       = auto()   # :

    # ── Special ───────────────────────────────────────────────────────────────
    EOF         = auto()
    NEWLINE     = auto()


# Reserved keywords mapped to their TokenType
KEYWORDS: dict[str, TokenType] = {
    "let":    TokenType.LET,
    "fn":     TokenType.FN,
    "if":     TokenType.IF,
    "else":   TokenType.ELSE,
    "while":  TokenType.WHILE,
    "for":    TokenType.FOR,
    "return": TokenType.RETURN,
    "true":   TokenType.TRUE,
    "false":  TokenType.FALSE,
    "null":   TokenType.NULL,
    "and":    TokenType.AND,
    "or":     TokenType.OR,
    "not":    TokenType.NOT,
}


class Token:
    """
    Represents a single lexical token produced by the Lexer.

    Attributes:
        type    (TokenType): The category of this token.
        value   (object):    The literal value (string, int, float, or None).
        line    (int):       1-based line number in the source file.
        column  (int):       1-based column number in the source file.
    """

    __slots__ = ("type", "value", "line", "column")

    def __init__(
        self,
        type_: TokenType,
        value: object,
        line: int = 0,
        column: int = 0,
    ) -> None:
        self.type   = type_
        self.value  = value
        self.line   = line
        self.column = column

    def __repr__(self) -> str:
        return (
            f"Token({self.type.name}, {self.value!r}, "
            f"line={self.line}, col={self.column})"
        )
