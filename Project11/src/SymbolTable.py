class SymbolTable:
    """
    Symbol Table for Jack Compiler. 
    Manages variable scopes and their attributes.
    """
    def __init__(self):
        # class scope (static, field)
        self.class_scope = {}
        # subroutine scope (argument, var)
        self.subroutine_scope = {}
        # counters for each kind
        self.indices = {
            'static': 0,
            'field': 0,
            'argument': 0,
            'var': 0
        }


    def start_subroutine(self):
        """Reset the subroutine's symbol table when starting a new subroutine."""
        self.subroutine_scope.clear()
        self.indices['argument'] = 0
        self.indices['var'] = 0


    def define(self, name, type, kind):
        """
        Define a new variable.
        kind: 'static', 'field', 'argument', 'var'
        """
        # get current index for the kind
        index = self.indices[kind]
        
        # create entry: {name: (type, kind, index)}
        entry = {'type': type, 'kind': kind, 'index': index}
        
        # store in the appropriate scope table
        if kind in ['static', 'field']:
            self.class_scope[name] = entry
        else:
            self.subroutine_scope[name] = entry
            
        # increment index
        self.indices[kind] += 1


    def var_count(self, kind):
        """Return the number of variables of the given kind in the current scope."""
        return self.indices.get(kind, 0)


    def kind_of(self, name):
        """
        Return the kind of the named variable: 'static', 'field', 'argument', 'var', or None
        """
        if name in self.subroutine_scope:
            return self.subroutine_scope[name]['kind']
        elif name in self.class_scope:
            return self.class_scope[name]['kind']
        return None


    def type_of(self, name):
        """Return the type of the named variable (int, boolean, className...)."""
        if name in self.subroutine_scope:
            return self.subroutine_scope[name]['type']
        elif name in self.class_scope:
            return self.class_scope[name]['type']
        return None


    def index_of(self, name):
        """Return the index of the named variable."""
        if name in self.subroutine_scope:
            return self.subroutine_scope[name]['index']
        elif name in self.class_scope:
            return self.class_scope[name]['index']
        return None