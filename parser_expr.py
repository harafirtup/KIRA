from dataclasses import dataclass
from typing import List, Tuple, Any

# AST Node Definitions (Immutable)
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


# Functional Expression Parser Functions
def parse_factor(tokens: List[Any]) -> Tuple[ASTNode, List[Any]]:
    if not tokens:
        raise SyntaxError("SyntaxError at end of input: expected expression or factor")

    token = tokens[0]

    if token.type == 'INTEGER':
        return IntNode(int(token.lexeme)), tokens[1:]

    elif token.type == 'IDENTIFIER':
        return IdNode(token.lexeme), tokens[1:]

    elif token.type == 'LPAREN':
        remaining = tokens[1:]
        expr, remaining = parse_expr(remaining)

        if not remaining or remaining[0].type != 'RPAREN':
            err_token = remaining[0] if remaining else token
            raise SyntaxError(f"SyntaxError at line {err_token.line}, col {err_token.col}: expected ')'")

        return expr, remaining[1:]

    else:
        raise SyntaxError(f"SyntaxError at line {token.line}, col {token.col}: unexpected token '{token.lexeme}'")


def parse_term(tokens: List[Any]) -> Tuple[ASTNode, List[Any]]:
    left, remaining = parse_factor(tokens)

    while remaining and remaining[0].type == 'ARITH OP' and remaining[0].lexeme in ('*', '/', '%'):
        op_token = remaining[0]
        right, remaining = parse_factor(remaining[1:])
        left = BinOpNode(op_token.lexeme, left, right)

    return left, remaining


def parse_expr(tokens: List[Any]) -> Tuple[ASTNode, List[Any]]:
    left, remaining = parse_term(tokens)

    while remaining and remaining[0].type == 'ARITH OP' and remaining[0].lexeme in ('+', '-'):
        op_token = remaining[0]
        right, remaining = parse_term(remaining[1:])
        left = BinOpNode(op_token.lexeme, left, right)

    return left, remaining


def parse_cond(tokens: List[Any]) -> Tuple[ASTNode, List[Any]]:
    left, remaining = parse_expr(tokens)

    if not remaining or remaining[0].type != 'REL OP':
        err_token = remaining[0] if remaining else tokens[-1]
        raise SyntaxError(f"SyntaxError at line {err_token.line}, col {err_token.col}: expected relational operator")

    op_token = remaining[0]
    right, remaining = parse_expr(remaining[1:])

    return RelOpNode(op_token.lexeme, left, right), remaining