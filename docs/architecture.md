# NovaLang Architecture

## Overview

NovaLang is implemented as a classic **tree-walking interpreter** in four phases:

```
Source Code (.nova)
       │
       ▼
  ┌─────────┐
  │  Lexer  │   Phase 1: Lexical Analysis
  └────┬────┘   novalang/lexer.py
       │  Token Stream
       ▼
  ┌─────────┐
  │ Parser  │   Phase 2: Syntax Analysis
  └────┬────┘   novalang/parser.py
       │  Abstract Syntax Tree (AST)
       ▼
  ┌─────────────────┐
  │  Interpreter    │   Phase 3+4: Semantic Analysis + Execution
  └────────┬────────┘   novalang/interpreter.py
           │  Environment Chain (Scopes)
           ▼
        Output
```

---

## Module Responsibilities

### `tokens.py` — Token Definitions
Defines `TokenType` (enum) and `Token` (dataclass). Every lexical unit in the language is represented as a `Token` with type, value, and source location.

### `lexer.py` — Lexical Analysis (Phase 1)
`Lexer` converts raw source text into a flat list of `Token` objects. It handles:
- Multi-character operators (`==`, `!=`, `<=`, `>=`)
- String escape sequences
- Integer and float literals
- Keyword recognition
- Single-line `//` comments
- Source-location tracking (line + column)

### `ast_nodes.py` — AST Node Types
Plain Python classes for every syntactic construct. Nodes carry `line`/`column` metadata for error reporting. The AST is the boundary between the parser and interpreter — both sides depend only on this module.

### `parser.py` — Syntax Analysis (Phase 2)
`Parser` implements a hand-written **recursive descent parser** that converts a token stream into an AST. Operator precedence is handled via the precedence-climbing method (six levels: logical-or, logical-and, equality, comparison, term, factor).

### `environment.py` — Scope Chain
`Environment` implements a **linked list of symbol tables**. Each nested scope (block, function call) creates a child environment pointing to its parent. Variable lookup walks the chain; new declarations (`let`) are always in the innermost frame.

### `interpreter.py` — Execution (Phase 4)
`Interpreter` implements a **visitor pattern** via Python's `getattr` dispatch (`_exec_IfStatement`, `_eval_BinaryExpression`, etc.). It:
- Evaluates expressions recursively
- Manages the environment stack
- Implements short-circuit logical evaluation
- Wraps `return` as a Python exception (`ReturnValue`) for clean call-stack unwinding
- Provides built-in functions as Python callables registered in the global scope

### `errors.py` — Error System
A hierarchy of `NovaError` subclasses that render professional, coloured error messages with source-line context and caret indicators.

### `repl.py` — Interactive Shell
Wraps the interpreter in a persistent session loop. Each input is lexed, parsed, and executed against a shared global environment.

### `main.py` — CLI Entry Point
`argparse`-based CLI: run a `.nova` file or launch the REPL.

---

## Key Design Decisions

### Why tree-walking instead of bytecode?
Tree-walking is simpler to implement and debug. For a portfolio project it keeps the source–execution mapping transparent. A bytecode VM or LLVM backend would be the natural next step for production performance.

### Why Python exceptions for `return`?
Using `ReturnValue(Exception)` avoids threading a return-value sentinel through every `_execute` method. It lets the call stack unwind naturally, identical to how Python itself implements `StopIteration` for generators.

### Why recursive descent?
Recursive descent parsers mirror the grammar directly. Each non-terminal in the BNF grammar maps to one method in the parser, making it easy to extend the language.

---

## Extending NovaLang

To add a new statement (e.g. `break` in loops):

1. Add `BREAK` to `TokenType` and `KEYWORDS` in `tokens.py`.
2. Add a `BreakStatement` node in `ast_nodes.py`.
3. Parse it in `parser.py` inside `_statement()`.
4. Handle it in `interpreter.py` by raising a `BreakSignal` exception, caught in `_exec_WhileStatement`.

To add a new built-in function, register a Python callable in `Interpreter._register_builtins()`.
