"""Shared AST node + syntax-error types. (Token lives in tokens.py.)"""
from typing import NamedTuple, Tuple


class Node(NamedTuple):           # immutable AST node
    label: str                    # exactly the printed line, e.g. "Let x", "BinOp +", "Then"
    children: Tuple["Node", ...] = ()


class KiraSyntaxError(Exception):
    """line/col are None when the error is at end of input."""
    def __init__(self, message, line=None, col=None):
        super().__init__(message)
        self.message, self.line, self.col = message, line, col

    def __str__(self):
        if self.line is None:
            return f"SyntaxError at end of input: {self.message}"
        return f"SyntaxError at line {self.line}, col {self.col}: {self.message}"