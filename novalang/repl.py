"""
NovaLang REPL (Read–Eval–Print Loop)
Interactive shell with persistent environment and history.
"""

from __future__ import annotations

import sys

from .lexer       import Lexer
from .parser      import Parser
from .interpreter import Interpreter
from .errors      import NovaError

_BANNER = r"""
  _   _                   _
 | \ | | _____   ____ _  | |    __ _ _ __   __ _
 |  \| |/ _ \ \ / / _` | | |   / _` | '_ \ / _` |
 | |\  | (_) \ V / (_| | | |__| (_| | | | | (_| |
 |_| \_|\___/ \_/ \__,_| |_____\__,_|_| |_|\__, |
                                             |___/
 v1.0  |  type 'exit' or Ctrl-D to quit
"""

_HELP = """
Available commands:
  exit      — quit the REPL
  help      — show this message
  env       — list all variables in scope

Type any NovaLang expression or statement and press Enter.
Multiple lines are supported; end with a blank line.
"""


def run_repl() -> None:
    """Start an interactive NovaLang REPL session."""
    print(_BANNER)
    interpreter = Interpreter()

    while True:
        try:
            source = _read_input()
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye!")
            break

        source = source.strip()
        if not source:
            continue
        if source.lower() in ("exit", "quit"):
            print("Goodbye!")
            break
        if source.lower() == "help":
            print(_HELP)
            continue
        if source.lower() == "env":
            _show_env(interpreter)
            continue

        _run(source, interpreter)


def _read_input() -> str:
    """
    Read one logical 'chunk' of input.
    If the first line ends with '{', keep reading until a blank line.
    """
    line = input(">> ")
    if line.endswith("{"):
        lines = [line]
        while True:
            cont = input(".. ")
            lines.append(cont)
            if not cont.strip():
                break
        return "\n".join(lines)
    return line


def _run(source: str, interpreter: Interpreter) -> None:
    """Lex, parse, and execute *source*, pretty-printing the result."""
    try:
        lines  = source.splitlines()
        tokens = Lexer(source).tokenize()
        ast    = Parser(tokens, lines).parse()

        # Re-use the interpreter's persistent global environment
        result: object = None
        for stmt in ast.body:
            result = interpreter._execute(stmt)

        if result is not None:
            print(_display(result))

    except NovaError as err:
        print(err, file=sys.stderr)
    except Exception as err:        # catch-all so the REPL doesn't crash
        print(f"Unexpected error: {err}", file=sys.stderr)


def _display(value: object) -> str:
    from .interpreter import NovaFunction
    if value is None:
        return "null"
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, NovaFunction):
        return repr(value)
    return str(value)


def _show_env(interpreter: Interpreter) -> None:
    from .interpreter import NovaFunction
    names = interpreter._env.all_names()
    if not names:
        print("(empty environment)")
        return
    for name in sorted(set(names)):
        try:
            val = interpreter._env.get(name)
            if not callable(val):
                print(f"  {name} = {_display(val)}")
        except Exception:
            pass
