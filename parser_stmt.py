"""Najihah: statement / block part of the KIRA recursive-descent parser.

  * the grammar is transformed first (left recursion removed, left factoring applied)
  * one procedure per nonterminal, including the new primed ones
  * lookahead decides the production; an epsilon-branch is taken only when the
    lookahead is in FOLLOW(that nonterminal); otherwise it is a syntax error
  * accept only when the start procedure finishes AND the input is exhausted ($)

Functional style (brief, "Functional" row): every procedure is  (tokens, pos) -> (node(s), new_pos).
tokens is an immutable tuple, nodes are immutable dataclasses, there are no globals that change
and no loops: repetition is recursion.

Transformed grammar (P2 part)
  program     -> item_list
  item_list   -> item item_list'
  item_list'  -> item item_list' | eps          (left recursion removed)
  item        -> decl | stmt
  decl        -> 'let' id '=' expr ';'
  stmt        -> assign | if_stmt | while_stmt | print_stmt
  assign      -> id '=' expr ';'
  if_stmt     -> 'if' '(' cond ')' block if_tail
  if_tail     -> 'else' block | eps              (left factoring: both if-rules shared a prefix)
  while_stmt  -> 'while' '(' cond ')' block
  print_stmt  -> 'print' '(' expr ')' ';'
  block       -> '{' stmt_list '}'
  stmt_list   -> stmt stmt_list'
  stmt_list'  -> stmt stmt_list' | eps          (left recursion removed)
  cond        -> expr relop expr

FIRST / FOLLOW used below
  FIRST(stmt)        = { id, if, while, print }
  FIRST(item)        = { let, id, if, while, print }
  FOLLOW(item_list') = { $ }
  FOLLOW(stmt_list') = { } }
  FOLLOW(if_tail)    = { let, id, if, while, print, }, $ }
"""
import re
from dataclasses import dataclass
from typing import Tuple
from kira_common import KiraSyntaxError
from parser_expr import ASTNode, RelOpNode, parse_expr   # P3's expression parser + node classes


# ---------- statement node (same base class as P3's expression nodes) --------
@dataclass(frozen=True)
class StmtNode(ASTNode):
    """Program, Let x, Assign x, Print, If, While, Then, Else, Body.
    print_ast() already prints any ASTNode that has .children."""
    label: str
    children: Tuple[ASTNode, ...] = ()

    def display(self) -> str:
        return self.label


# ---------- adapter to P3's parse_expr (list in, (node, remaining list) out) --
def parse_expr_at(tokens, pos):
    """Call P3's parse_expr at position pos; return (node, new_pos).
    P3's SyntaxError messages are converted to KiraSyntaxError."""
    try:
        node, remaining = parse_expr(list(tokens[pos:]))
    except SyntaxError as err:
        raise to_kira_error(str(err))
    return node, len(tokens) - len(remaining)


def to_kira_error(msg):
    at_line = re.match(r"SyntaxError at line (\d+), col (\d+): (.*)", msg)
    if at_line:
        return KiraSyntaxError(at_line.group(3), int(at_line.group(1)), int(at_line.group(2)))
    at_end = re.match(r"SyntaxError at end of input: (.*)", msg)
    if at_end:
        return KiraSyntaxError(at_end.group(1))
    return KiraSyntaxError(msg)


# ---------- FIRST / FOLLOW sets (constants, never modified) ------------------
FIRST_STMT = frozenset({"id", "if", "while", "print"})
FIRST_ITEM = FIRST_STMT | {"let"}
FOLLOW_ITEM_LIST_P = frozenset({"$"})
FOLLOW_STMT_LIST_P = frozenset({"}"})
FOLLOW_IF_TAIL = FIRST_ITEM | {"}", "$"}


# ---------- small pure helpers ----------------------------------------------
def peek(tokens, pos):
    """Token at pos, or None at end of input."""
    return tokens[pos] if pos < len(tokens) else None


def lookahead(tokens, pos):
    """Terminal name of the next token: 'id', 'int', a keyword/punctuation lexeme, or '$'."""
    tok = peek(tokens, pos)
    if tok is None:
        return "$"
    if tok.type == "IDENTIFIER":
        return "id"
    if tok.type == "INTEGER":
        return "int"
    return tok.lexeme


def fail(tokens, pos, expected):
    """SyntaxError for 'we wanted <expected> here'."""
    tok = peek(tokens, pos)
    if tok is None:
        return KiraSyntaxError(f"expected {expected}")
    return KiraSyntaxError(f"expected {expected} before {tok.lexeme!r}", tok.line, tok.col)


def match(tokens, pos, terminal, shown=None):
    """match(t): error unless the next token is exactly t; otherwise advance."""
    if lookahead(tokens, pos) == terminal:
        return pos + 1
    raise fail(tokens, pos, shown or repr(terminal))


# ---------- program / item_list ---------------------------------------------
def parse_program(tokens):
    """program -> item_list. Accepts only if all input is consumed."""
    tokens = tuple(tokens)
    items, pos = parse_item_list(tokens, 0)
    if pos != len(tokens):                      # input must be exhausted ($)
        raise fail(tokens, pos, "a statement")
    return StmtNode("Program", items)


def parse_item_list(tokens, pos):
    """item_list -> item item_list'"""
    item, pos = parse_item(tokens, pos)
    rest, pos = parse_item_list_prime(tokens, pos)
    return (item,) + rest, pos


def parse_item_list_prime(tokens, pos):
    """item_list' -> item item_list' | eps"""
    la = lookahead(tokens, pos)
    if la in FIRST_ITEM:
        item, pos = parse_item(tokens, pos)
        rest, pos = parse_item_list_prime(tokens, pos)
        return (item,) + rest, pos
    if la in FOLLOW_ITEM_LIST_P:                # eps: only at end of input
        return (), pos
    raise unexpected(tokens, pos, "a statement")


def unexpected(tokens, pos, expected):
    tok = peek(tokens, pos)
    if tok is None:
        return KiraSyntaxError(f"expected {expected}")
    return KiraSyntaxError(f"unexpected {tok.lexeme!r}, expected {expected}", tok.line, tok.col)


# ---------- item / decl / stmt ----------------------------------------------
def parse_item(tokens, pos):
    """item -> decl | stmt"""
    la = lookahead(tokens, pos)
    if la == "let":
        return parse_decl(tokens, pos)
    if la in FIRST_STMT:
        return parse_stmt(tokens, pos)
    raise unexpected(tokens, pos, "a statement")


def parse_decl(tokens, pos):
    """decl -> 'let' id '=' expr ';'"""
    pos = match(tokens, pos, "let")
    name_tok = peek(tokens, pos)
    pos = match(tokens, pos, "id", "an identifier")
    pos = match(tokens, pos, "=")
    expr, pos = parse_expr_at(tokens, pos)
    pos = match(tokens, pos, ";")
    return StmtNode(f"Let {name_tok.lexeme}", (expr,)), pos


def parse_stmt(tokens, pos):
    """stmt -> assign | if_stmt | while_stmt | print_stmt"""
    la = lookahead(tokens, pos)
    if la == "id":
        return parse_assign(tokens, pos)
    if la == "if":
        return parse_if(tokens, pos)
    if la == "while":
        return parse_while(tokens, pos)
    if la == "print":
        return parse_print(tokens, pos)
    if la == "let":
        tok = peek(tokens, pos)
        raise KiraSyntaxError("'let' declarations are only allowed at the top level",
                              tok.line, tok.col)
    raise unexpected(tokens, pos, "a statement")


def parse_assign(tokens, pos):
    """assign -> id '=' expr ';'"""
    name_tok = peek(tokens, pos)
    pos = match(tokens, pos, "id", "an identifier")
    pos = match(tokens, pos, "=")
    expr, pos = parse_expr_at(tokens, pos)
    pos = match(tokens, pos, ";")
    return StmtNode(f"Assign {name_tok.lexeme}", (expr,)), pos


def parse_print(tokens, pos):
    """print_stmt -> 'print' '(' expr ')' ';'"""
    pos = match(tokens, pos, "print")
    pos = match(tokens, pos, "(")
    expr, pos = parse_expr_at(tokens, pos)
    pos = match(tokens, pos, ")")
    pos = match(tokens, pos, ";")
    return StmtNode("Print", (expr,)), pos


# ---------- cond ------------------------------------------------------------
def parse_cond(tokens, pos):
    """cond -> expr relop expr"""
    left, pos = parse_expr_at(tokens, pos)
    tok = peek(tokens, pos)
    if tok is None or tok.type != "REL_OP":
        raise fail(tokens, pos, "a relational operator (==, !=, <, >, <=, >=)")
    right, pos = parse_expr_at(tokens, pos + 1)
    return RelOpNode(tok.lexeme, left, right), pos


def parse_paren_cond(tokens, pos):
    """'(' cond ')'  -- shared by if and while"""
    pos = match(tokens, pos, "(")
    cond, pos = parse_cond(tokens, pos)
    pos = match(tokens, pos, ")")
    return cond, pos


# ---------- while / if ------------------------------------------------------
def parse_while(tokens, pos):
    """while_stmt -> 'while' '(' cond ')' block"""
    pos = match(tokens, pos, "while")
    cond, pos = parse_paren_cond(tokens, pos)
    body, pos = parse_block(tokens, pos, "Body")
    return StmtNode("While", (cond, body)), pos


def parse_if(tokens, pos):
    """if_stmt -> 'if' '(' cond ')' block if_tail"""
    pos = match(tokens, pos, "if")
    cond, pos = parse_paren_cond(tokens, pos)
    then_block, pos = parse_block(tokens, pos, "Then")
    tail, pos = parse_if_tail(tokens, pos)
    return StmtNode("If", (cond, then_block) + tail), pos


def parse_if_tail(tokens, pos):
    """if_tail -> 'else' block | eps"""
    la = lookahead(tokens, pos)
    if la == "else":
        else_block, pos = parse_block(tokens, pos + 1, "Else")
        return (else_block,), pos
    if la in FOLLOW_IF_TAIL:                    # eps
        return (), pos
    raise unexpected(tokens, pos, "a statement")


# ---------- block / stmt_list -----------------------------------------------
def parse_block(tokens, pos, label):
    """block -> '{' stmt_list '}'   -> StmtNode(label, statements)"""
    pos = match(tokens, pos, "{")
    stmts, pos = parse_stmt_list(tokens, pos)
    pos = match(tokens, pos, "}")
    return StmtNode(label, stmts), pos


def parse_stmt_list(tokens, pos):
    """stmt_list -> stmt stmt_list'"""
    stmt, pos = parse_stmt(tokens, pos)
    rest, pos = parse_stmt_list_prime(tokens, pos)
    return (stmt,) + rest, pos


def parse_stmt_list_prime(tokens, pos):
    """stmt_list' -> stmt stmt_list' | eps"""
    la = lookahead(tokens, pos)
    if la in FIRST_STMT or la == "let":         # 'let' -> parse_stmt gives the nice error
        stmt, pos = parse_stmt(tokens, pos)
        rest, pos = parse_stmt_list_prime(tokens, pos)
        return (stmt,) + rest, pos
    if la in FOLLOW_STMT_LIST_P:                # eps: only before '}'
        return (), pos
    raise fail(tokens, pos, "'}'")