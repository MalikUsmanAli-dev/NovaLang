# Contributing to NovaLang

Thank you for your interest! Contributions are welcome.

## Development Setup

```bash
git clone https://github.com/<your-username>/NovaLang.git
cd NovaLang
pip install pytest
```

## Running Tests

```bash
python -m pytest tests/ -v
```

Aim for **> 90% coverage**. Add tests in `tests/test_novalang.py` for any new feature.

## Adding a Language Feature

1. **Lexer** — Add the token type to `tokens.py` and handle the character(s) in `lexer.py`.
2. **AST** — Add a node class to `ast_nodes.py`.
3. **Parser** — Parse the new construct in `parser.py`.
4. **Interpreter** — Add `_exec_<NodeName>` or `_eval_<NodeName>` to `interpreter.py`.
5. **Tests** — Add unit tests covering the happy path and error cases.
6. **Docs** — Update `docs/language_spec.md` and add an example in `examples/`.

## Code Style

- Follow PEP 8.
- Use type hints on all public functions.
- Keep methods short (< 30 lines where possible).
- Add a one-line docstring to every public class and method.

## Pull Request Process

1. Fork the repo and create a feature branch.
2. Write tests first (TDD is encouraged).
3. Ensure all tests pass: `python -m pytest tests/`.
4. Open a PR with a clear description of the change.
