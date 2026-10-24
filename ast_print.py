from functools import reduce
from typing import Any, Tuple
from parser_expr import ASTNode, BinOpNode, RelOpNode


def children_of(node: ASTNode) -> Tuple[ASTNode, ...]:
    """Child nodes in order: left/right for operators, .children for statement nodes."""
    if isinstance(node, (BinOpNode, RelOpNode)):
        return (node.left, node.right)
    return tuple(getattr(node, 'children', ()))


def render_ast(node: ASTNode, level: int = 0) -> Tuple[str, ...]:
    """Return the tree as a tuple of lines: this node first, then every child one level deeper."""
    this_line = ("  " * level + node.display(),)
    return reduce(lambda lines, child: lines + render_ast(child, level + 1),
                  children_of(node), this_line)


def print_ast(node: Any, level: int = 0) -> None:
    """Print the AST as an indented text tree, one node per line."""
    print("\n".join(render_ast(node, level)))