
# ast_print.py

def clean_name(name):
    if name.endswith("Node"):
        return name[:-4]
    return name


# ---------- GET NODE LABEL -----------------------------------------

def get_node_label(node):

    # Statement nodes from parser_stmt.py
    if hasattr(node, "label") and hasattr(node, "children"):
        return node.label

    # Expression nodes from parser_expr.py
    node_type = clean_name(type(node).__name__)

    if hasattr(node, "value"):
        return f"{node_type} {node.value}"

    if hasattr(node, "name"):
        return f"{node_type} {node.name}"

    if hasattr(node, "op"):
        return f"{node_type} {node.op}"

    return node_type


# ---------- GET CHILDREN -------------------------------------------

def get_children(node):

    # StmtNode: Program, If, Else, Print, etc.
    if hasattr(node, "children"):
        return node.children

    # Expression nodes: BinOp and RelOp
    if hasattr(node, "left") and hasattr(node, "right"):
        return (node.left, node.right)

    # Leaf nodes: IntNode and IdNode
    return ()


# ---------- PRINT AST ----------------------------------------------

def print_ast(node, indent=0):

    if node is None:
        return

    # Handle multiple root statements
    if isinstance(node, (list, tuple)):
        if indent == 0:
            print("Program")

        for item in node:
            print_ast(item, indent + 2)

        return

    label = get_node_label(node)

    print(" " * indent + label)

    # Print all children recursively
    for child in get_children(node):
        print_ast(child, indent + 2)


# ---------- GRAPHVIZ -----------------------------------------------

def save_ast_to_dot(node, filename="output_ast.dot"):

    lines = [
        "digraph AST {",
        '    node [shape=box, fontname="Arial"];'
    ]

    counter = [0]

    def traverse(n):

        if n is None:
            return None

        curr_id = counter[0]
        counter[0] += 1

        label = get_node_label(n)

        # Escape special characters for Graphviz
        label = label.replace("\\", "\\\\")
        label = label.replace('"', '\\"')
        label = label.replace("\n", "\\n")

        lines.append(
            f'    node{curr_id} [label="{label}"];'
        )

        # Connect parent to children
        for child in get_children(n):

            child_id = traverse(child)

            if child_id is not None:
                lines.append(
                    f'    node{curr_id} -> node{child_id};'
                )

        return curr_id

    # parse_program already returns a Program node
    if isinstance(node, (list, tuple)):

        root_id = counter[0]
        counter[0] += 1

        lines.append(
            f'    node{root_id} [label="Program"];'
        )

        for item in node:
            child_id = traverse(item)

            if child_id is not None:
                lines.append(
                    f'    node{root_id} -> node{child_id};'
                )

    else:
        traverse(node)

    lines.append("}")

    with open(filename, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
