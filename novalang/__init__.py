"""
NovaLang — a modern scripting language written in Python 3.
"""

from .lexer       import Lexer
from .parser      import Parser
from .interpreter import Interpreter
from .errors      import NovaError, LexError, ParseError, RuntimeError_

__version__ = "1.0.0"
__all__ = ["Lexer", "Parser", "Interpreter", "NovaError", "LexError", "ParseError", "RuntimeError_"]
