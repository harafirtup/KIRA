from typing import Any
from parser_expr import ASTNode, BinOpNode, RelOpNode

def print_ast(node: Any, level: int = 0) -> None:
    """
    Recursively prints the AST with two spaces of indentation per level.
    """
    indent = " " * level

    if isinstance(node, ASTNode):
        print(indent + node.display())

        if isinstance(node, (BinOpNode, RelOpNode)):
            print_ast(node.left, level + 1)
            print_ast(node.right, level + 1)
        elif hasattr(node, 'children') and node.children:
            for child in node.children:
                print_ast(child, level + 1)
    elif isinstance(node, list):
        for item in node:
            print_ast(item, level)