import sys
from lexer import Lexer
from parser_stmt import parse_program
from kira_common import KiraSyntaxError
from ast_print import render

#token types in the output
TYPE_ORDER = ["KEYWORD", "IDENTIFIER", "INTEGER", "ARITH_OP", "REL_OP", "ASSIGN",
              "LPAREN", "RPAREN", "LBRACE", "RBRACE", "SEMICOLON"]

def main():
    if len(sys.argv) < 2:
        print("Usage: py main.py <file.kira>")
        return

    path = sys.argv[1]
    try:
        with open(path, encoding="utf-8") as f:
            text = f.read()
    except OSError:
        print(f"Cannot open file: {path}")
        return

    lexer = Lexer(text)
    tokens, errors = lexer.make_tokens()

    # 1. Token stream
    print("== TOKEN STREAM ==")
    print("LINE  COL  TYPE        LEXEME")
    for t in tokens:
        print(f"{t.line:>4} {t.col:>4}  {t.type:<11} {t.lexeme}")

    # 2. Lexical errors
    for e in errors:
        print(e.as_string())

    # 3. Token counts
    total, counts = lexer.count_tokens()
    print()
    print("== TOKEN COUNTS ==")
    print(f"Total tokens: {total}")
    for type_name in TYPE_ORDER:
        if type_name in counts:
            print(f"  {type_name:<11} {counts[type_name]}")

    # If the lexer found errors, the parser must not run
    if errors:
        print()
        print(f"{len(errors)} lexical error(s). Parsing skipped.")
        return

    # 4. Parser + AST
    print()
    print("== AST ==")
    sys.setrecursionlimit(20000)
    try:
        tree = parse_program(tokens)
        print("\n".join(render(tree)))
    except KiraSyntaxError as e:
        print(e)
    except RecursionError:
        print("SyntaxError at end of input: program is nested too deeply")

main()