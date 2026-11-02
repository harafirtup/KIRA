# ast_print.py

def print_ast(node, indent=0):
    if node is None:
        return

    node_type = type(node).__name__
    details = ""
    if hasattr(node, 'value') and node.value is not None:
        details = f" {node.value}"
    elif hasattr(node, 'op') and node.op is not None:
        details = f" {node.op}"
    elif hasattr(node, 'name') and node.name is not None:
        details = f" {node.name}"

    print(" " * indent + f"{node_type}{details}")

    for attr in dir(node):
        if not attr.startswith('_'):
            val = getattr(node, attr)
            if callable (val): #skip built in method
                continue
            if isinstance(val, (list,tuple)):
                for item in val:
                    if hasattr(item, '__class__') and not isinstance(item, (int, str, float, bool, type(None))):
                        print_ast(item, indent + 2)
            elif val is not None and not isinstance(val, (int, str, float, bool, tuple, dict, type(None))):
                if hasattr(val, '__class__'):
                    print_ast(val, indent + 2)


# GRAPHVIZ
def save_ast_to_dot(node, filename="output_ast.dot"):
    lines = ["digraph AST {", " node [shape=box, fontname=\"Arial\"];"]
    counter = [0]

    def get_node_label(n):
        name = type(n).__name__
        if hasattr(n, 'value') and n.value is not None:
            return f"{name}\\n{n.value}"
        if hasattr(n, 'op') and n.op is not None:
            return f"{name}\\n{n.op}"
        if hasattr(n, 'name') and n.name is not None:
            return f"{name}\\n{n.name}"
        return name

    def traverse(n):
        if n is None:
            return None
        curr_id = counter[0]
        counter[0] += 1

        label = get_node_label(n)
        lines.append(f' node{curr_id} [label="{label}"];')

        for attr in dir(n):
            if not attr.startswith('_'):
                val = getattr(n, attr)
                if callable(val):
                    continue
                if isinstance(val, (list, tuple)):
                    for item in val:
                        if hasattr(item, '__class__') and not isinstance(item, (int, str, float, bool, tuple, dict, type(None))):
                            child_id = traverse(item)
                            if child_id is not None:
                                lines.append(f' node{curr_id} -> node{child_id};')
                elif val is not None and not isinstance(val, (int, str, float, bool, tuple, dict, type(None))):
                    if hasattr(val, '__class__'):
                            child_id = traverse(val)
                            if child_id is not None:
                                lines.append(f' node{curr_id} -> node{child_id};')

        return curr_id

    traverse(node)
    lines.append("}")

    with open(filename, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))