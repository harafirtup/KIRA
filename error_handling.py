from lexer import Lexer
 
 
def make_message(error_type, line, col, text):
    if line is None:
        return f"{error_type} at end of input: {text}"
    return f"{error_type} at line {line}, col {col}: {text}"
 
 
def bad_encoding_message(path):
    # The file is not valid UTF-8, so find the line and column of the bad byte
    with open(path, "rb") as f:
        data = f.read()
    try:
        data.decode("utf-8")
    except UnicodeDecodeError as err:
        line = data.count(b"\n", 0, err.start) + 1
        col = err.start - data.rfind(b"\n", 0, err.start)
        return make_message("LexicalError", line, col, "invalid character (not valid UTF-8)")
    return make_message("LexicalError", 1, 1, "invalid character (not valid UTF-8)")
 
 
def bad_integer_message(path):
    # A number token that int() cannot read, so it will find which one it is
    with open(path, encoding="utf-8") as f:
        tokens, errors = Lexer(f.read()).make_tokens()
    for token in tokens:
        if token.type == "INTEGER":
            try:
                int(token.lexeme)
            except ValueError:
                shown = token.lexeme[:20]
                if len(token.lexeme) > 20:
                    shown = shown + "..."
                return make_message("LexicalError", token.line, token.col, f"invalid integer '{shown}'")
    return make_message("LexicalError", 1, 1, "invalid integer")
 
 
def unexpected_message(err):
    # If have other crash, still print a proper error line and never a traceback
    return make_message("SyntaxError", None, None, f"unexpected problem ({type(err).__name__})")