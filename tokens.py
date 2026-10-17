# Token Class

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

class Token: 
    def __init__(self, type, lexeme, line, col):
        self.type = type
        self.lexeme = lexeme
        self.line = line
        self.col = col

    def __repr__(self):
        return f'Token({self.type}, {repr(self.lexeme)})'
