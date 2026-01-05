class Parser:
    """Parser class to compile Jack code into XML."""

    def __init__(self, tokenizer, output_file):
        self.tokenizer = tokenizer
        self.output = open(output_file, 'w')
        self.indent_level = 0


    def close(self):
        self.output.close()


    def _write(self, text):
        """Writes text to output with current indentation."""
        self.output.write(('  ' * self.indent_level) + text + '\n')


    def _write_token(self):
        """Writes the current token in XML format."""
        tag = self.tokenizer.tag
        val = self.tokenizer.token
        self._write(f'<{tag}> {val} </{tag}>')


    def _write_token_and_move(self):
        """Writes the current token and moves to the next."""
        self._write_token()
        self.tokenizer.next()


    # --------------- Structure ---------------

    def class_structure(self):
        self._write('<class>')
        self.indent_level += 1

        self._write_token_and_move() # 'class'
        self._write_token_and_move() # className
        self._write_token_and_move() # '{'

        # Class Var Dec
        while self.tokenizer.token_type == 'KEYWORD' and \
              self.tokenizer.token in ['static', 'field']:
            self.class_var_dec()

        # Subroutine Dec
        while self.tokenizer.token_type == 'KEYWORD' and \
              self.tokenizer.token in ['constructor', 'function', 'method']:
            self.subroutine_dec()

        self._write_token_and_move() # '}'
        self.indent_level -= 1
        self._write('</class>')


    def class_var_dec(self):
        self._write('<classVarDec>')
        self.indent_level += 1
        
        self._write_token_and_move() # static/field
        self._write_token_and_move() # type
        self._write_token_and_move() # varName

        while self.tokenizer.token_type == 'SYMBOL' and self.tokenizer.token == ',':
            self._write_token_and_move() # ','
            self._write_token_and_move() # varName
        
        self._write_token_and_move() # ';'
        self.indent_level -= 1
        self._write('</classVarDec>')


    def subroutine_dec(self):
        self._write('<subroutineDec>')
        self.indent_level += 1

        self._write_token_and_move() # constructor/function/method
        self._write_token_and_move() # void/type
        self._write_token_and_move() # subroutineName
        self._write_token_and_move() # '('
        self.parameter_list()
        self._write_token_and_move() # ')'
        self.subroutine_body()

        self.indent_level -= 1
        self._write('</subroutineDec>')


    def parameter_list(self):
        self._write('<parameterList>')
        self.indent_level += 1

        if self.tokenizer.token_type != 'SYMBOL' or self.tokenizer.token != ')':
            self._write_token_and_move() # type
            self._write_token_and_move() # varName
            while self.tokenizer.token_type == 'SYMBOL' and self.tokenizer.token == ',':
                self._write_token_and_move() # ','
                self._write_token_and_move() # type
                self._write_token_and_move() # varName
        
        self.indent_level -= 1
        self._write('</parameterList>')


    def subroutine_body(self):
        self._write('<subroutineBody>')
        self.indent_level += 1

        self._write_token_and_move() # '{'
        while self.tokenizer.token_type == 'KEYWORD' and self.tokenizer.token == 'var':
            self.var_dec()
        
        self.statements()
        self._write_token_and_move() # '}'

        self.indent_level -= 1
        self._write('</subroutineBody>')


    def var_dec(self):
        self._write('<varDec>')
        self.indent_level += 1

        self._write_token_and_move() # 'var'
        self._write_token_and_move() # type
        self._write_token_and_move() # varName

        while self.tokenizer.token_type == 'SYMBOL' and self.tokenizer.token == ',':
            self._write_token_and_move() # ','
            self._write_token_and_move() # varName
        
        self._write_token_and_move() # ';'
        self.indent_level -= 1
        self._write('</varDec>')


    # --------------- Statement ---------------

    def statements(self):
        self._write('<statements>')
        self.indent_level += 1

        while self.tokenizer.token_type == 'KEYWORD':
            kw = self.tokenizer.token
            if kw == 'let':
                self.let_statement()
            elif kw == 'if':
                self.if_statement()
            elif kw == 'while':
                self.while_statement()
            elif kw == 'do':
                self.do_statement()
            elif kw == 'return':
                self.return_statement()
            else:
                break
        
        self.indent_level -= 1
        self._write('</statements>')


    def let_statement(self):
        self._write('<letStatement>')
        self.indent_level += 1
        self._write_token_and_move() # 'let'
        self._write_token_and_move() # varName
        if self.tokenizer.token_type == 'SYMBOL' and self.tokenizer.token == '[':
            self._write_token_and_move() # '['
            self.expression()
            self._write_token_and_move() # ']'
        
        self._write_token_and_move() # '='
        self.expression()
        self._write_token_and_move() # ';'
        self.indent_level -= 1
        self._write('</letStatement>')


    def if_statement(self):
        self._write('<ifStatement>')
        self.indent_level += 1
        self._write_token_and_move() # 'if'
        self._write_token_and_move() # '('
        self.expression()
        self._write_token_and_move() # ')'
        self._write_token_and_move() # '{'
        self.statements()
        self._write_token_and_move() # '}'
        
        if self.tokenizer.token_type == 'KEYWORD' and self.tokenizer.token == 'else':
            self._write_token_and_move() # 'else'
            self._write_token_and_move() # '{'
            self.statements()
            self._write_token_and_move() # '}'
            
        self.indent_level -= 1
        self._write('</ifStatement>')


    def while_statement(self):
        self._write('<whileStatement>')
        self.indent_level += 1
        self._write_token_and_move() # 'while'
        self._write_token_and_move() # '('
        self.expression()
        self._write_token_and_move() # ')'
        self._write_token_and_move() # '{'
        self.statements()
        self._write_token_and_move() # '}'
        self.indent_level -= 1
        self._write('</whileStatement>')


    def do_statement(self):
        self._write('<doStatement>')
        self.indent_level += 1
        self._write_token_and_move() # 'do'
        self._write_token_and_move() # subroutineName or className/varName
        self.subroutine_call_rest()
        self._write_token_and_move() # ';'
        self.indent_level -= 1
        self._write('</doStatement>')


    def return_statement(self):
        self._write('<returnStatement>')
        self.indent_level += 1
        self._write_token_and_move() # 'return'
        if not (self.tokenizer.token_type == 'SYMBOL' and self.tokenizer.token == ';'):
            self.expression()
        self._write_token_and_move() # ';'
        self.indent_level -= 1
        self._write('</returnStatement>')


    # --------------- Expression ---------------

    def expression(self):
        self._write('<expression>')
        self.indent_level += 1
        
        self.term()
        
        # (op term)*
        ops = ['+', '-', '*', '/', '&amp;', '|', '&lt;', '&gt;', '=']
        # Note: XML entities are handled in tokenizer, but logic checks plain symbol
        while self.tokenizer.token_type == 'SYMBOL' and self.tokenizer.token in ops:
            self._write_token_and_move() # op
            self.term()
            
        self.indent_level -= 1
        self._write('</expression>')


    def term(self):
        self._write('<term>')
        self.indent_level += 1
        
        tt = self.tokenizer.token_type
        
        if tt == 'INT_CONST' or tt == 'STRING_CONST':
            self._write_token_and_move()
        elif tt == 'KEYWORD' and self.tokenizer.token in ['true', 'false', 'null', 'this']:
            # keywordConstant: true, false, null, this
            self._write_token_and_move()
        elif tt == 'IDENTIFIER':
            # varName, varName[expr], subroutineCall
            self._write_token_and_move() # identifier
            
            sym = self.tokenizer.token if self.tokenizer.token_type == 'SYMBOL' else ''
            
            if sym == '[': # varName[expression]
                self._write_token_and_move() # '['
                self.expression()
                self._write_token_and_move() # ']'
            elif sym == '(' or sym == '.': # subroutineCall
                self.subroutine_call_rest()
        elif tt == 'SYMBOL':
            sym = self.tokenizer.token
            if sym == '(': # (expression)
                self._write_token_and_move() # '('
                self.expression()
                self._write_token_and_move() # ')'
            elif sym == '-' or sym == '~': # unaryOp term
                self._write_token_and_move() # unaryOp
                self.term()
                
        self.indent_level -= 1
        self._write('</term>')


    def subroutine_call_rest(self):
        sym = self.tokenizer.token
        
        if sym == '(': # subroutineName(expressionList)
            self._write_token_and_move() # '('
            self.expression_list()
            self._write_token_and_move() # ')'
        elif sym == '.': # (className|varName).subroutineName(expressionList)
            self._write_token_and_move() # '.'
            self._write_token_and_move() # subroutineName
            self._write_token_and_move() # '('
            self.expression_list()
            self._write_token_and_move() # ')'


    def expression_list(self):
        self._write('<expressionList>')
        self.indent_level += 1
        
        # (expression (',' expression)*)?
        if not (self.tokenizer.token_type == 'SYMBOL' and self.tokenizer.token == ')'):
            self.expression()
            while self.tokenizer.token_type == 'SYMBOL' and self.tokenizer.token == ',':
                self._write_token_and_move() # ','
                self.expression()
                
        self.indent_level -= 1
        self._write('</expressionList>')