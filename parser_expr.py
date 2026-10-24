from dataclasses import dataclass
from typing import List, Tuple, Any


# ---------- AST node definitions (immutable) ---------------------------------
@dataclass(frozen=True)
class ASTNode:
    def display(self) -> str:
        raise NotImplementedError


@dataclass(frozen=True)
class IntNode(ASTNode):
    value: int

    def display(self) -> str:
        return f"Int {self.value}"


@dataclass(frozen=True)
class IdNode(ASTNode):
    name: str

    def display(self) -> str:
        return f"Id {self.name}"


@dataclass(frozen=True)
class BinOpNode(ASTNode):
    op: str
    left: ASTNode
    right: ASTNode

    def display(self) -> str:
        return f"BinOp {self.op}"


@dataclass(frozen=True)
class RelOpNode(ASTNode):
    op: str
    left: ASTNode
    right: ASTNode

    def display(self) -> str:
        return f"RelOp {self.op}"


# ---------- error helper ------------------------------------------------------
def syntax_error(tokens: List[Any], expected: str) -> SyntaxError:
    """Error at the next token, or at end of input when no token is left."""
    if not tokens:
        return SyntaxError(f"SyntaxError at end of input: expected {expected}")
    tok = tokens[0]
    return SyntaxError(
        f"SyntaxError at line {tok.line}, col {tok.col}: expected {expected} before '{tok.lexeme}'")


def is_op(tokens: List[Any], ops: Tuple[str, ...]) -> bool:
    """True if the next token is an arithmetic operator from ops."""
    return bool(tokens) and tokens[0].type == 'ARITH_OP' and tokens[0].lexeme in ops


# ---------- expr -> term expr' -----------------------------------------------
def parse_expr(tokens: List[Any]) -> Tuple[ASTNode, List[Any]]:
    left, remaining = parse_term(tokens)
    return parse_expr_prime(left, remaining)


def parse_expr_prime(left: ASTNode, tokens: List[Any]) -> Tuple[ASTNode, List[Any]]:
    """expr' -> ('+' | '-') term expr' | eps"""
    if is_op(tokens, ('+', '-')):
        right, remaining = parse_term(tokens[1:])
        return parse_expr_prime(BinOpNode(tokens[0].lexeme, left, right), remaining)
    return left, tokens                                   # eps


# ---------- term -> factor term' ---------------------------------------------
def parse_term(tokens: List[Any]) -> Tuple[ASTNode, List[Any]]:
    left, remaining = parse_factor(tokens)
    return parse_term_prime(left, remaining)


def parse_term_prime(left: ASTNode, tokens: List[Any]) -> Tuple[ASTNode, List[Any]]:
    """term' -> ('*' | '/' | '%') factor term' | eps"""
    if is_op(tokens, ('*', '/', '%')):
        right, remaining = parse_factor(tokens[1:])
        return parse_term_prime(BinOpNode(tokens[0].lexeme, left, right), remaining)
    return left, tokens                                   # eps


# ---------- factor -> id | int | '(' expr ')' --------------------------------
def parse_factor(tokens: List[Any]) -> Tuple[ASTNode, List[Any]]:
    if not tokens:
        raise SyntaxError("SyntaxError at end of input: expected an expression")

    token = tokens[0]

    if token.type == 'INTEGER':
        return IntNode(int(token.lexeme)), tokens[1:]

    if token.type == 'IDENTIFIER':
        return IdNode(token.lexeme), tokens[1:]

    if token.type == 'LPAREN':
        expr, remaining = parse_expr(tokens[1:])
        if not remaining or remaining[0].type != 'RPAREN':
            raise syntax_error(remaining, "')'")
        return expr, remaining[1:]

    raise syntax_error(tokens, "an expression")


# ---------- cond -> expr relop expr ------------------------------------------
def parse_cond(tokens: List[Any]) -> Tuple[ASTNode, List[Any]]:
    left, remaining = parse_expr(tokens)

    if not remaining or remaining[0].type != 'REL_OP':
        raise syntax_error(remaining, "a relational operator")

    right, remaining_after = parse_expr(remaining[1:])
    return RelOpNode(remaining[0].lexeme, left, right), remaining_after