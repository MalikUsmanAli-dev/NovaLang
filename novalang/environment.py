"""
NovaLang Environment (Symbol Table / Scope Chain)
Implements lexical scoping via a chain of Environment objects.
Each function call and block creates a new child environment.
"""

from __future__ import annotations
from .errors import UndefinedVariableError


class Environment:
    """
    A single scope frame that holds variable bindings.

    Scoping rules
    ─────────────
    * Lookup walks the chain: current → parent → … → global.
    * Assignment updates the frame that **owns** the binding.
    * New variables are always created in the *current* frame.

    Parameters
    ----------
    parent : Environment | None
        The enclosing (outer) scope; None for the global scope.
    """

    def __init__(self, parent: Environment | None = None) -> None:
        self._store:  dict[str, object] = {}
        self._parent: Environment | None = parent

    # ── Variable access ────────────────────────────────────────────────────────

    def get(self, name: str, line: int = 0, column: int = 0) -> object:
        """
        Look up *name* in this scope and its ancestors.

        Raises
        ------
        UndefinedVariableError
            If *name* is not found anywhere in the scope chain.
        """
        if name in self._store:
            return self._store[name]
        if self._parent is not None:
            return self._parent.get(name, line, column)
        raise UndefinedVariableError(
            f"Undefined variable '{name}'",
            line=line or None,
            column=column or None,
        )

    def set(self, name: str, value: object) -> None:
        """
        Declare a **new** variable in the current scope frame.
        Call this for `let` declarations.
        """
        self._store[name] = value

    def assign(self, name: str, value: object, line: int = 0, column: int = 0) -> None:
        """
        Update an **existing** variable anywhere in the scope chain.
        Call this for re-assignment (bare `name = value`).

        Raises
        ------
        UndefinedVariableError
            If *name* has never been declared.
        """
        if name in self._store:
            self._store[name] = value
            return
        if self._parent is not None:
            self._parent.assign(name, value, line, column)
            return
        raise UndefinedVariableError(
            f"Cannot assign to undeclared variable '{name}'. "
            f"Use 'let {name} = ...' to declare it first.",
            line=line or None,
            column=column or None,
        )

    # ── Introspection ──────────────────────────────────────────────────────────

    def all_names(self) -> list[str]:
        """Return all variable names visible from this scope."""
        names = list(self._store.keys())
        if self._parent:
            names += self._parent.all_names()
        return names

    def __repr__(self) -> str:
        depth = 0
        env: Environment | None = self._parent
        while env:
            depth += 1
            env = env._parent
        return f"<Environment depth={depth} vars={list(self._store.keys())}>"
