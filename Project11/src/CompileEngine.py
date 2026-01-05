from SymbolTable import SymbolTable
from VMWriter import VMWriter

class CompileEngine:
    """
    Compiles a Jack program into VM code.
    """
    def __init__(self, tokenizer, output_file):
        self.tokenizer = tokenizer
        self.symbol_table = SymbolTable()
        self.vm_writer = VMWriter(output_file)
        self.class_name = ''
        self.label_counter = 0


    def close(self):
        self.vm_writer.close()


    def _next(self):
        """Writes the current token and moves to the next."""
        self.tokenizer.next()

    
    def _new_label(self):
        """Generate a new unique label."""
        self.label_counter += 1
        return f"LABEL{self.label_counter}"


    # --------------- Structure ---------------

    def class_structure(self):
        self._next() # 'class'
        self.class_name = self.tokenizer.token

        self._next() # className
        self._next() # '{'

        # Class Var Dec
        while self.tokenizer.token_type == 'KEYWORD' and \
              self.tokenizer.token in ['static', 'field']:
            self.class_var_dec()

        # Subroutine Dec
        while self.tokenizer.token_type == 'KEYWORD' and \
              self.tokenizer.token in ['constructor', 'function', 'method']:
            self.subroutine_dec()

        self._next() # '}'


    def class_var_dec(self):
        kind = self.tokenizer.token  # 'static' or 'field'
        self._next()
        type_ = self.tokenizer.token  # type
        self._next()
        name = self.tokenizer.token  # varName
        self._next()
        self.symbol_table.define(name, type_, kind)

        while self.tokenizer.token_type == 'SYMBOL' and self.tokenizer.token == ',':
            self._next() # ','
            name = self.tokenizer.token  # varName
            self._next() # varName
            self.symbol_table.define(name, type_, kind)
        
        self._next() # ';'


    def subroutine_dec(self):
        self.symbol_table.start_subroutine()
        kind = self.tokenizer.token  # constructor/function/method
        self._next()
        self._next() # void/type
        name = self.tokenizer.token  # subroutineName
        self._next()
        if kind == 'method':
            # first argument is 'this'
            self.symbol_table.define('this', self.class_name, 'argument')

        self._next() # '('
        self.parameter_list()
        self._next() # ')'
        
        self._next() # '{'
        while self.tokenizer.token_type == 'KEYWORD' and \
              self.tokenizer.token == 'var':
            self.var_dec()
        
        # Write function declaration: function Class.name n_locals
        n_locals = self.symbol_table.var_count('var')
        full_name = f"{self.class_name}.{name}"
        self.vm_writer.write_function(full_name, n_locals)

        if kind == 'constructor':
            # push constant n_fields; call Memory.alloc 1; pop pointer 0
            n_fields = self.symbol_table.var_count('field')
            self.vm_writer.write_push('constant', n_fields)
            self.vm_writer.write_call('Memory.alloc', 1)
            self.vm_writer.write_pop('pointer', 0)
        elif kind == 'method':
            # push argument 0; pop pointer 0
            self.vm_writer.write_push('argument', 0)
            self.vm_writer.write_pop('pointer', 0)
        self.statements()
        self._next() # '}'
    

    def parameter_list(self):
        if self.tokenizer.token_type != 'SYMBOL' or self.tokenizer.token != ')':
            type_ = self.tokenizer.token  # type
            self._next()
            name = self.tokenizer.token  # varName
            self._next()
            self.symbol_table.define(name, type_, 'argument')
            while self.tokenizer.token_type == 'SYMBOL' and self.tokenizer.token == ',':
                self._next() # ','
                type_ = self.tokenizer.token  # type
                self._next() # type
                name = self.tokenizer.token  # varName
                self._next() # varName
                self.symbol_table.define(name, type_, 'argument')


    def var_dec(self):
        self._next() # 'var'
        type_ = self.tokenizer.token  # type
        self._next() # type
        name = self.tokenizer.token  # varName
        self._next() # varName
        self.symbol_table.define(name, type_, 'var')

        while self.tokenizer.token_type == 'SYMBOL' and self.tokenizer.token == ',':
            self._next() # ','
            name = self.tokenizer.token  # varName
            self._next() # varName
            self.symbol_table.define(name, type_, 'var')
        
        self._next() # ';'


    # --------------- Statement ---------------

    def statements(self):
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
        

    def let_statement(self):
        self._next() # 'let'
        var_name = self.tokenizer.token
        self._next() # varName

        is_array = False
        if self.tokenizer.token_type == 'SYMBOL' and self.tokenizer.token == '[':
            is_array = True
            self._push_var(var_name)
            self._next() # '['
            self.expression()
            self._next() # ']'
            self.vm_writer.write_arithmetic('add')  # compute address
        
        self._next() # '='
        self.expression()
        self._next() # ';'

        if is_array:
            # for array assignment
            # pop temp 0; pop pointer 1; push temp 0; pop that 0
            self.vm_writer.write_pop('temp', 0)        # pop right value to temp 0
            self.vm_writer.write_pop('pointer', 1)     # pop array address to pointer 1
            self.vm_writer.write_push('temp', 0)       # push right value back
            self.vm_writer.write_pop('that', 0)        # pop the value to that 0
        else:
            self._pop_var(var_name)


    def if_statement(self):
        l1 = self._new_label() # else label
        l2 = self._new_label() # end label
        self._next() # 'if'
        self._next() # '('
        self.expression()
        self._next() # ')'

        self.vm_writer.write_arithmetic('not')
        self.vm_writer.write_if(l1) # if false goto l1
        
        self._next() # '{'
        self.statements()
        self._next() # '}'

        self.vm_writer.write_goto(l2) # goto end
        self.vm_writer.write_label(l1) # else label
        
        if self.tokenizer.token_type == 'KEYWORD' and self.tokenizer.token == 'else':
            self._next() # 'else'
            self._next() # '{'
            self.statements()
            self._next() # '}'
        
        self.vm_writer.write_label(l2) # end label
            

    def while_statement(self):
        l1 = self._new_label() # start label
        l2 = self._new_label() # end label

        self.vm_writer.write_label(l1) # start label

        self._next() # 'while'
        self._next() # '('
        self.expression()
        self._next() # ')'

        self.vm_writer.write_arithmetic('not')
        self.vm_writer.write_if(l2) # if false goto end label

        self._next() # '{'
        self.statements()
        self._next() # '}'

        self.vm_writer.write_goto(l1) # goto start label
        self.vm_writer.write_label(l2) # end label


    def do_statement(self):
        self._next() # 'do'
        name = self.tokenizer.token  # subroutineName|className|varName
        self._next() # subroutineName|className|varName
        self.subroutine_call(name)
        self._next() # ';'
        self.vm_writer.write_pop('temp', 0)  # discard return value


    def return_statement(self):
        self._next() # 'return'
        if not (self.tokenizer.token_type == 'SYMBOL' and self.tokenizer.token == ';'):
            self.expression()
        else:
            # void return
            self.vm_writer.write_push('constant', 0)
        self._next() # ';'
        self.vm_writer.write_return()


    # --------------- Expression ---------------

    def expression(self):
        self.term()
        
        # (op term)*
        ops = {'+': 'add', '-': 'sub', '*': 'call Math.multiply 2', '/': 'call Math.divide 2', 
               '&': 'and', '|': 'or', '<': 'lt', '>': 'gt', '=': 'eq'}
        while self.tokenizer.token_type == 'SYMBOL' and self.tokenizer.token in ops:
            op = ops[self.tokenizer.token]
            self._next() # op
            self.term()
            if op.startswith('call'):
                self.vm_writer.write_call(op.split()[1], int(op.split()[2]))
            else:
                self.vm_writer.write_arithmetic(op)


    def term(self):
        tt = self.tokenizer.token_type
        
        if tt == 'INT_CONST':
            self.vm_writer.write_push('constant', int(self.tokenizer.token))
            self._next()
        elif tt == 'STRING_CONST':
            self._string_const()
        elif tt == 'KEYWORD':
            kw = self.tokenizer.token
            if kw == 'true':
                self.vm_writer.write_push('constant', 0)
                self.vm_writer.write_arithmetic('not')
            elif kw in ['false', 'null']:
                self.vm_writer.write_push('constant', 0)
            elif kw == 'this':
                self.vm_writer.write_push('pointer', 0)
            self._next()
        elif tt == 'IDENTIFIER':
            name = self.tokenizer.token
            self._next()
            if self.tokenizer.token_type == 'SYMBOL':
                sym = self.tokenizer.token
                if sym == '[': # varName[expression]
                    self._push_var(name)
                    self._next() # '['
                    self.expression()
                    self._next() # ']'
                    self.vm_writer.write_arithmetic('add')  # compute address
                    self.vm_writer.write_pop('pointer', 1)  # pop address to pointer 1
                    self.vm_writer.write_push('that', 0)    # push that 0
                elif sym in ['(', '.']: # subroutine call
                    self.subroutine_call(name)
                else: # varName
                    self._push_var(name)
        elif tt == 'SYMBOL':
            sym = self.tokenizer.token
            if sym == '(': # (expression)
                self._next() # '('
                self.expression()
                self._next() # ')'
            elif sym == '-' or sym == '~': # unaryOp term
                self._next() # unaryOp
                self.term()
                if sym == '-':
                    self.vm_writer.write_arithmetic('neg')
                elif sym == '~':
                    self.vm_writer.write_arithmetic('not')


    def subroutine_call(self, name):
        n_args = 0
        func_name = name
        sym = self.tokenizer.token
        
        if sym == '(': # subroutineName(expressionList)
            self.vm_writer.write_push('pointer', 0)  # push 'this'
            n_args = 1
            func_name = f"{self.class_name}.{name}"
        elif sym == '.': # (className|varName).subroutineName(expressionList)
            self._next() # '.'
            sub_name = self.tokenizer.token # subroutineName
            self._next() # subroutineName

            type_ = self.symbol_table.type_of(name)
            if type_ is not None:
                n_args = 1
                self._push_var(name)
                func_name = f"{type_}.{sub_name}"
            else:
                # function/constructor call
                func_name = f"{name}.{sub_name}"
        
        self._next() # '('
        n_args += self.expression_list()
        self._next() # ')'
        self.vm_writer.write_call(func_name, n_args)


    def expression_list(self):
        count = 0
        # (expression (',' expression)*)?
        if not (self.tokenizer.token_type == 'SYMBOL' and self.tokenizer.token == ')'):
            self.expression()
            count += 1
            while self.tokenizer.token_type == 'SYMBOL' and self.tokenizer.token == ',':
                self._next() # ','
                self.expression()
                count += 1
                
        return count
    

    def _string_const(self):
        s = self.tokenizer.token
        self._next()
        self.vm_writer.write_push('constant', len(s))
        self.vm_writer.write_call('String.new', 1)
        for char in s:
            self.vm_writer.write_push('constant', ord(char))
            self.vm_writer.write_call('String.appendChar', 2)

    
    def _push_var(self, name):
        kind = self.symbol_table.kind_of(name)
        index = self.symbol_table.index_of(name)
        if kind == 'var': 
            kind = 'local'
        elif kind == 'field': 
            kind = 'this'
        self.vm_writer.write_push(kind, index)


    def _pop_var(self, name):
        kind = self.symbol_table.kind_of(name)
        index = self.symbol_table.index_of(name)
        if kind == 'var': 
            kind = 'local'
        elif kind == 'field': 
            kind = 'this'
        self.vm_writer.write_pop(kind, index)