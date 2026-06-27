"""
NovaLang — main entry point.
Usage:
    python -m novalang              # start REPL
    python -m novalang file.nova    # run a file
    python -m novalang --help
"""

from __future__ import annotations

import sys
import argparse

from .lexer       import Lexer
from .parser      import Parser
from .interpreter import Interpreter
from .repl        import run_repl
from .errors      import NovaError


def run_file(path: str) -> int:
    """Read, lex, parse, and execute *path*. Returns an exit code."""
    try:
        source = open(path, encoding="utf-8").read()
    except FileNotFoundError:
        print(f"NovaLang: file not found: {path!r}", file=sys.stderr)
        return 1
    except OSError as exc:
        print(f"NovaLang: cannot read file: {exc}", file=sys.stderr)
        return 1

    try:
        lines  = source.splitlines()
        tokens = Lexer(source, filename=path).tokenize()
        ast    = Parser(tokens, lines).parse()
        Interpreter(lines).interpret(ast)
        return 0
    except NovaError as err:
        print(err, file=sys.stderr)
        return 1
    except Exception as err:
        print(f"Internal error: {err}", file=sys.stderr)
        raise


def main() -> None:
    ap = argparse.ArgumentParser(
        prog="novalang",
        description="NovaLang interpreter — run a .nova file or start the REPL.",
    )
    ap.add_argument(
        "file",
        nargs="?",
        help="Path to a .nova source file. Omit to start the interactive REPL.",
    )
    ap.add_argument(
        "--version", action="version", version="NovaLang 1.0"
    )
    args = ap.parse_args()

    if args.file:
        sys.exit(run_file(args.file))
    else:
        run_repl()


if __name__ == "__main__":
    main()
