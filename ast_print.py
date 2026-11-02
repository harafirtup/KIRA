# ast_print.py

def clean_name(name):
    if name.endswith("Node"):
        return name[:-4]
    return name

def print_ast(node, indent=0):
    if node is None:
        return

    if isinstance(node, (list, tuple)):
        if indent == 0:
            print("Program")
            for item in node:
                print_ast(item, indent + 2)
        else:
            for item in node:
                print_ast(item, indent)
        return
    
    node_type = type(node).__name__

    if node_type == "StmtNode" and indent == 0:
        print("Program")
        for attr in dir(node):
            if not attr.startswith('_'):
                val = getattr(node, attr)
                if callable(val):
                    continue
                if isinstance(val, (list, tuple)):
                    for item in val:
                        if hasattr(item, '__class__') and not isinstance(item, (int, str, float, bool, tuple, dict, type(None))):
                            print_ast(item, indent + 2)
                elif val is not None and not isinstance(val, (int, str, float, bool, tuple, dict, type(None))):
                    if hasattr(val, '__class__'):
                        print_ast(val, indent + 2)
        return

    if node_type == "StmtNode":
        for attr in dir(node):
            if not attr.startswith('_'):
                val = getattr(node, attr)
                if callable(val):
                    continue
                if isinstance(val, (list, tuple)):
                    for item in val:
                        if hasattr(item,'__class__') and not isinstance (item, (int, str, float, bool, tuple, dict, type(None))):
                            print_ast(item, indent)
                elif val is not None and not isinstance(val, (int, str, float, bool, tuple, dict, type(None))):
                    if hasattr(val,'__class__'):
                        print_ast(val, indent)
        return

    display_name = clean_name(node_type)
    details = ""
    if hasattr(node, 'value') and node.value is not None:
        details = f" {node.value}"
    elif hasattr(node, 'op') and node.op is not None:
        details = f" {node.op}"
    elif hasattr(node, 'name') and node.name is not None:
        details = f" {node.name}"

    print(" " * indent + f"{display_name}{details}")

    for attr in dir(node):
        if not attr.startswith('_'):
            val = getattr(node, attr)
            if callable(val):
                continue
            if isinstance(val, (list, tuple)):
                for item in val:
                    if hasattr(item, '__class__') and not isinstance(item, (int, str, float, bool, tuple, dict, type(None))):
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
        if name == "StmtNode":
            name = "Program"
        else:
            name = clean_name(name)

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

    root_id = counter[0]
    counter[0] +=1
    lines.append(f' node{root_id}[label="Program]')

    statements=[]
    if isinstance(node, (list,tuple)):
        statements = node
    else:
        for attr in dir(node):
            if not attr.startswith(''):
                val = getattr(node, attr)
                if isinstance(val, (list, tuple)) and len(val)>0:
                    if any(hasattr(item,'__class__') for item in val):
                        statements = val
                        break


    if not statements:
        child_id = traverse(node)
        if child_id is not None and child_id != root_id:
            lines.append(f' node{root_id} -> node{child_id};')
    else:
        for item in statements:
            child_id = traverse(item)
            if child_id is not None:
                lines.append(f' node{root_id} -> node{child_id};')
    
    lines.append("}")

    with open(filename, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))