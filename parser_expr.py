from kira_common import Node, KiraSyntaxError


def parse_expr(tokens, pos):
    left, pos = parse_term(tokens, pos)
    return _tail(tokens, pos, left, ("+", "-"), parse_term)


def parse_term(tokens, pos):
    left, pos = parse_factor(tokens, pos)
    return _tail(tokens, pos, left, ("*", "/", "%"), parse_factor)


def _tail(tokens, pos, left, ops, sub):
    t = tokens[pos] if pos < len(tokens) else None
    if t is not None and t.type == "ARITH_OP" and t.lexeme in ops:
        right, pos = sub(tokens, pos + 1)
        return _tail(tokens, pos, Node(f"BinOp {t.lexeme}", (left, right)), ops, sub)
    return left, pos


def parse_factor(tokens, pos):
    t = tokens[pos] if pos < len(tokens) else None
    if t is None:
        raise KiraSyntaxError("expected an expression")
    if t.type == "IDENTIFIER":
        return Node(f"Id {t.lexeme}"), pos + 1
    if t.type == "INTEGER":
        return Node(f"Int {t.lexeme}"), pos + 1
    if t.type == "LPAREN":
        e, pos = parse_expr(tokens, pos + 1)
        t2 = tokens[pos] if pos < len(tokens) else None
        if t2 is None or t2.type != "RPAREN":
            raise (KiraSyntaxError("expected ')'") if t2 is None else
                   KiraSyntaxError(f"expected ')' before {t2.lexeme!r}", t2.line, t2.col))
        return e, pos + 1
    raise KiraSyntaxError(f"expected an expression before {t.lexeme!r}", t.line, t.col)