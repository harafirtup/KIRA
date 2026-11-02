from typing import Any, Tuple
from parser_expr import ASTNode, BinOpNode, RelOpNode


def children_of(node: ASTNode) -> Tuple[ASTNode, ...]:
    if isinstance(node, (BinOpNode, RelOpNode)):
        return (node.left, node.right)
    return tuple(getattr(node, 'children', ()))


def render_ast(node: ASTNode, level: int = 0) -> Tuple[str, ...]:
    lines = (" " * level + node.display(),)
    for child in children_of(node):
        lines += render_ast(child, level + 1)
    return lines


def print_ast(node: Any, level: int = 0) -> None:
    print("\n".join(render_ast(node, level)))