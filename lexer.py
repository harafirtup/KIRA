# Lexer
from tokens import *

SINGLE = {'+': ARITH_OP, '-': ARITH_OP, '*': ARITH_OP, '/': ARITH_OP, '%': ARITH_OP,
          '(': LPAREN, ')': RPAREN, '{': LBRACE, '}': RBRACE, ';': SEMICOLON
          }

# Error

class LexicalError:
    def __init__(self,line,col,message):
        self.line = line
        self.col = col
        self.message = message
    def as_string(self):
        return f"LexicalError at line {self.line}, col {self.col}: {self.message}"

class Lexer: 
    def __init__(self, text):
        self.text = text
        self.pos = -1
        self.current_char = None
        self.line = 1
        self.col = 0
        self.tokens = []
        self.errors = []
        self.advance()

    def advance(self):
        if self.current_char == '\n':
            self.line += 1
            self.col = 0
        self.pos += 1
        self.col += 1
        self.current_char = self.text[self.pos] if self.pos < len(self.text) else None
   
    def make_tokens(self):

        while self.current_char != None:
            if self.current_char in ' \t\r\n':
                self.advance()
            elif self.current_char == '#':
                self.skip_comment()
            elif self.current_char in SINGLE:
                self.tokens.append(Token(SINGLE[self.current_char], self.current_char, self.line, self.col))
                self.advance()
            elif self.current_char.isalpha():
                self.scan_word()
            elif self.current_char.isdigit():
                self.scan_number()
            elif self.current_char in ['<', '>', '=', '!']:
                self.scan_operator()
            else:
                self.errors.append(LexicalError(self.line, self.col, f"invalid character: '{self.current_char}'"))
                self.advance()
        return self.tokens, self.errors

    def skip_comment(self):
        while self.current_char != None and self.current_char != '\n':
            self.advance()
        self.advance()  # Skip the newline character

    def scan_word(self):
        start_line = self.line
        start_col = self.col
        word = ''
        while self.current_char != None and (self.current_char.isalnum() or self.current_char == '_'):
            word += self.current_char
            self.advance()
        if word in KEYWORDS:
            self.tokens.append(Token(KEYWORD, word, start_line, start_col))
        else:
            self.tokens.append(Token(IDENTIFIER, word, start_line, start_col))

    def scan_number(self):
        start_line = self.line
        start_col = self.col
        number = ''
        while self.current_char != None and self.current_char.isdigit():
            number += self.current_char
            self.advance()

        if self.current_char != None and (self.current_char.isalpha() or self.current_char == '_'):
            while self.current_char != None and (self.current_char.isalnum() or self.current_char == '_'):
                number += self.current_char
                self.advance()
            self.errors.append(LexicalError(start_line, start_col, f"malformed token '{number}'"))
            return

        self.tokens.append(Token(INTEGER, number, start_line, start_col))

    def scan_operator(self):
        start_line = self.line
        start_col = self.col
        op = self.current_char
        self.advance()

        if op in ('!', '=', '<', '>') and self.current_char == '=':
            op += self.current_char
            self.advance()
        if op == '!':
            self.errors.append(LexicalError(start_line, start_col, f"invalid operator '{op}'"))
            return
        token_type = ASSIGN if op == '=' else REL_OP
        self.tokens.append(Token(token_type, op, start_line, start_col))

    def count_tokens(self):
        counts = {}
        for t in self.tokens:
            counts[t.type] = counts.get(t.type, 0) + 1
        return len(self.tokens), counts