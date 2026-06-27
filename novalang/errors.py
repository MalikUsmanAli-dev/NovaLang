"""
NovaLang Error System
Professional, colourful error messages with source location and caret hints.
"""

from __future__ import annotations


# ── ANSI colour helpers ────────────────────────────────────────────────────────

_BOLD   = "\033[1m"
_RED    = "\033[91m"
_YELLOW = "\033[93m"
_CYAN   = "\033[96m"
_RESET  = "\033[0m"


def _fmt(text: str, *codes: str) -> str:
    """Apply ANSI codes, stripping them when output is not a tty."""
    import sys
    if not sys.stdout.isatty():
        return text
    return "".join(codes) + text + _RESET


# ── Base exception ─────────────────────────────────────────────────────────────

class NovaError(Exception):
    """
    Base class for all NovaLang runtime and compile-time errors.

    Parameters
    ----------
    message : str
        Human-readable description of the error.
    line : int | None
        1-based source line where the error occurred.
    column : int | None
        1-based column where the error occurred.
    source_line : str | None
        The raw text of the offending source line (used to draw the caret).
    """

    def __init__(
        self,
        message: str,
        line: int | None = None,
        column: int | None = None,
        source_line: str | None = None,
    ) -> None:
        self.message     = message
        self.line        = line
        self.column      = column
        self.source_line = source_line
        super().__init__(self._render())

    # ── pretty rendering ───────────────────────────────────────────────────────

    def _render(self) -> str:
        """Build a multi-line, formatted error string."""
        label = _fmt(f"\n{self._kind()} Error", _BOLD, _RED)
        lines: list[str] = [label]

        if self.line is not None:
            loc = f"Line {self.line}"
            if self.column is not None:
                loc += f", Column {self.column}"
            lines.append(_fmt(loc, _YELLOW))

        lines.append("")
        lines.append(_fmt(self.message, _BOLD))

        if self.source_line is not None and self.line is not None:
            lines.append("")
            prefix = f"{self.line:>4} | "
            lines.append(_fmt(prefix, _CYAN) + self.source_line.rstrip())
            if self.column is not None:
                caret_indent = " " * (len(prefix) + self.column - 1)
                lines.append(_fmt(caret_indent + "^", _RED, _BOLD))

        lines.append("")
        return "\n".join(lines)

    def _kind(self) -> str:
        """Override in subclasses to label the error category."""
        return "NovaLang"


# ── Specialised error types ────────────────────────────────────────────────────

class LexError(NovaError):
    """Raised by the Lexer when an unrecognised character is encountered."""
    def _kind(self) -> str:
        return "Lexical"


class ParseError(NovaError):
    """Raised by the Parser for syntax / grammar violations."""
    def _kind(self) -> str:
        return "Syntax"


class RuntimeError_(NovaError):          # avoid shadowing Python builtin
    """Raised by the Interpreter for runtime type or value errors."""
    def _kind(self) -> str:
        return "Runtime"


class UndefinedVariableError(RuntimeError_):
    """Raised when a variable is referenced before assignment."""
    def _kind(self) -> str:
        return "Undefined Variable"


class UndefinedFunctionError(RuntimeError_):
    """Raised when a function is called that hasn't been defined."""
    def _kind(self) -> str:
        return "Undefined Function"


class ReturnValue(Exception):
    """
    Internal control-flow sentinel used to unwind the call stack on `return`.
    Not a user-visible error.
    """
    def __init__(self, value: object) -> None:
        self.value = value
