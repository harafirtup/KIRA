def render(node, depth=0):
    return ("  " * depth + node.label,) + tuple(
        line for child in node.children for line in render(child, depth + 1))