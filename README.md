# NovaLang 🚀

[![Python 3.12+](https://img.shields.io/badge/python-3.12%2B-blue?logo=python)](https://www.python.org/)
[![Tests](https://img.shields.io/badge/tests-84%20passing-brightgreen)](#testing)
[![Coverage](https://img.shields.io/badge/coverage-%3E90%25-brightgreen)](#testing)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![PRs Welcome](https://img.shields.io/badge/PRs-welcome-brightgreen.svg)](docs/contributing.md)

> A modern scripting language built from scratch in Python — demonstrating compiler engineering from lexical analysis to tree-walking interpretation.

---

## What Is NovaLang?

NovaLang is a **complete, hand-written programming language interpreter** built to showcase real compiler engineering skills. It is a portfolio project implementing all four classic phases of language processing: lexing, parsing, semantic analysis, and execution.

```nova
// Fibonacci in NovaLang
fn fib(n) {
    if n <= 1 { return n; }
    return fib(n - 1) + fib(n - 2);
}

let i = 0;
while i <= 10 {
    print("fib(" + i + ") = " + fib(i));
    i = i + 1;
}
```

---

## Architecture

```
Source Code (.nova)
       │
       ▼
  ┌─────────┐
  │  Lexer  │  ← lexer.py      converts source text → token stream
  └────┬────┘
       │ Token[]
       ▼
  ┌─────────┐
  │ Parser  │  ← parser.py     recursive-descent → Abstract Syntax Tree
  └────┬────┘
       │ AST
       ▼
  ┌──────────────┐
  │ Interpreter  │  ← interpreter.py  tree-walking execution
  │              │  ← environment.py  lexical scope chain
  └──────┬───────┘
         │
         ▼
       Output
```

### Modules

| File | Role |
|------|------|
| `tokens.py` | Token types (enum) and Token dataclass |
| `lexer.py` | Phase 1 — converts source text to tokens |
| `ast_nodes.py` | AST node class hierarchy |
| `parser.py` | Phase 2 — recursive descent parser |
| `environment.py` | Lexical scope chain (symbol tables) |
| `interpreter.py` | Phase 3+4 — semantic checks + execution |
| `errors.py` | Coloured, location-aware error messages |
| `repl.py` | Interactive Read-Eval-Print Loop |
| `main.py` | CLI entry point |

---

## Installation

```bash
git clone https://github.com/MalikUsmanAli-dev/NovaLang.git
cd NovaLang
pip install pytest          # only needed for running tests
```

No external runtime dependencies — pure Python 3.12+.

---

## Usage

### Run a `.nova` file

```bash
python -m novalang.main examples/fibonacci.nova
python -m novalang.main examples/calculator.nova
python -m novalang.main examples/adventure.nova
```

### Start the interactive REPL

```bash
python -m novalang.main
```

```
  _   _                   _
 | \ | | _____   ____ _  | |    __ _ _ __   __ _
 ...
NovaLang v1.0  |  type 'exit' or Ctrl-D to quit

>> let x = 10;
>> x * x;
100
>> fn square(n) { return n * n; }
>> square(7);
49
>> exit
```

---

## Language Syntax

### Variables

```nova
let name = "Usman";
let age  = 22;
let pi   = 3.14159;
```

### Functions and Recursion

```nova
fn factorial(n) {
    if n <= 1 { return 1; }
    return n * factorial(n - 1);
}

print(factorial(10));  // 3628800
```

### Loops

```nova
let count = 0;
while count < 5 {
    print("count: " + count);
    count = count + 1;
}
```

### Conditionals

```nova
if age >= 18 {
    print("Adult");
} else {
    print("Minor");
}
```

### Built-in Functions

```nova
print("hello");          // print to stdout
let s = input("Name: "); // read from stdin
len("hello");            // 5
type(42);                // "integer"
str(3.14);               // "3.14"
int("42");               // 42
```

---

## Error Messages

NovaLang produces professional, location-aware errors:

```
Undefined Variable Error
Line 14, Column 7

Undefined variable 'salary'

  14 | print(salary);
             ^
```

---

## Testing

```bash
python -m pytest tests/ -v
```

**84 tests** covering:
- Lexer: all token types, escape sequences, error cases
- Parser: every AST node, operator precedence, error cases
- Interpreter: literals, arithmetic, strings, variables, comparisons, loops, functions, recursion, builtins, closures, edge cases

---

## Examples

| File | Demonstrates |
|------|-------------|
| `examples/calculator.nova` | Functions, arithmetic, conditionals |
| `examples/fibonacci.nova` | Recursion, iterative loops |
| `examples/factorial.nova` | Recursion vs. iteration comparison |
| `examples/primes.nova` | Nested logic, modulo, while loops |
| `examples/adventure.nova` | Functions, conditionals, game logic |

---

## Key Engineering Concepts Demonstrated

- **Recursive descent parsing** — each grammar rule is a method
- **Pratt operator precedence** — expression parsing with 6 precedence levels
- **Lexical scoping** — linked `Environment` chain (closure support)
- **Visitor pattern** — `getattr`-based dispatch in the interpreter
- **Control flow via exceptions** — `ReturnValue` for clean call-stack unwinding
- **Source location tracking** — every token carries line + column
- **Professional error reporting** — ANSI colours, caret indicators

---

## Extending the Language

To add a new feature (e.g. `break` in while loops):

1. Add `BREAK` to `TokenType` in `tokens.py`
2. Add a `BreakStatement` node to `ast_nodes.py`
3. Parse it in `parser.py`
4. Raise a `BreakSignal` exception in `interpreter.py`, caught in `_exec_WhileStatement`

See [docs/architecture.md](docs/architecture.md) and [docs/contributing.md](docs/contributing.md) for full details.

---

## Documentation

- [Language Specification](docs/language_spec.md)
- [Architecture Guide](docs/architecture.md)
- [Contributing](docs/contributing.md)

---

## Author

**Usman** — Computer Science student, Air University Aerospace & Aviation Campus, Kamra, Pakistan.

Built as a Final Year Project companion demonstrating compiler engineering fundamentals.

---

## License

MIT — see [LICENSE](LICENSE).
