from lark import Lark
from ast_builder import ASTBuilder


class SpecParser:
    def __init__(self, spec_file):
        self.spec_file = spec_file

        with open(self.spec_file, 'r', encoding='utf-8') as f:
            grammar = f.read()

        self.parser = Lark(grammar, start="start", parser="lalr")
        self.ast_builder = ASTBuilder()

    def parse(self, code):
        tree = self.parser.parse(code)
        ast = self.ast_builder.transform(tree)
        return ast