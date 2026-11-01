# Token Class

# Token declaration for the lexer
KEYWORD = 'KEYWORD'
KEYWORDS = {
    'let','if','else','while', 'print'}
IDENTIFIER = 'IDENTIFIER'
INTEGER = 'INTEGER'
ARITH_OP = 'ARITH_OP'
REL_OP = 'REL_OP'
ASSIGN = 'ASSIGN'
LPAREN = 'LPAREN'
RPAREN = 'RPAREN'
LBRACE = 'LBRACE'
RBRACE = 'RBRACE'
SEMICOLON = 'SEMICOLON'

# Token class to represent a token with its type, lexeme, line number, and column number
class Token: 
    def __init__(self, type, lexeme, line, col):
        self.type = type
        self.lexeme = lexeme
        self.line = line
        self.col = col

# Display the token type and lexeme when printing the token object
    def __repr__(self):
        return f'Token({self.type}, {repr(self.lexeme)})'
