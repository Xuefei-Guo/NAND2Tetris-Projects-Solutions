import re

class Tokenizer:
    # Regex patterns
    KEYWORD = '(?P<KEYWORD>class|constructor|function|method|field|static|var|int|char|boolean|void|true|false|null|this|let|do|if|else|while|return)\\b'
    SYMBOL = '(?P<SYMBOL>[\\{\\}\\(\\)\\[\\]\\.\\,\\;\\+\\-\\*\\/\\&\\|\\<\\>\\=\\~])'
    INT_CONST = '(?P<INT_CONST>\\d+)'
    STRING_CONST = '(?P<STRING_CONST>"(?:[^"\n]|"")*")'
    IDENTIFIER = '(?P<IDENTIFIER>[a-zA-Z_][a-zA-Z0-9_]*)'

    # Compile the master pattern
    TOKEN_REGEX = re.compile('|'.join([KEYWORD, SYMBOL, INT_CONST, STRING_CONST, IDENTIFIER]))


    def __init__(self, input_file):
        """Initialize the tokenizer with the input .jack file."""
        with open(input_file, 'r') as f:
            self.content = f.read()
        
        self.clean_content = self._remove_comments(self.content)
        self.tokens = self._tokenize(self.clean_content)
        self.current_token = None
        self.next_token = None
        
        # Initialize first token
        self.next()


    def _remove_comments(self, text):
        """Remove all comments from the input text."""
        # Remove // comments
        text = re.sub(r'//.*', '', text)
        # Remove /* */ comments
        text = re.sub(r'/\*.*?\*/', '', text, flags=re.DOTALL)
        return text


    def _tokenize(self, text):
        """Generate tokens from the cleaned text."""
        for match in self.TOKEN_REGEX.finditer(text):
            kind = match.lastgroup
            value = match.group()
            if kind == 'STRING_CONST':
                value = value[1:-1] # Remove quotes
            yield (kind, value)


    def has_more_tokens(self):
        """Check if there are more tokens."""
        return self.current_token is not None


    def next(self):
        """Advance to the next token."""
        try:
            self.current_token = next(self.tokens)
        except StopIteration:
            self.current_token = None


    @property
    def token_type(self):
        """Get the type of the current token."""
        if self.current_token is None:
            return None
        return self.current_token[0]


    @property
    def tag(self):
        """Get the XML tag for the current token type."""
        t_type = self.token_type
        if t_type == 'KEYWORD':
            return 'keyword'
        elif t_type == 'SYMBOL':
            return 'symbol'
        elif t_type == 'IDENTIFIER':
            return 'identifier'
        elif t_type == 'INT_CONST':
            return 'integerConstant'
        elif t_type == 'STRING_CONST':
            return 'stringConstant'
        else:
            raise ValueError(f"Unknown token type: {t_type}")

    
    @property
    def token(self):
        """Get the value of the current token, with XML special characters handled."""
        if self.current_token is None:
            return None
        token = self.current_token[1]
        # XML special characters
        if token == '<':
             return '&lt;'
        if token == '>' :
             return '&gt;'
        if token == '&':
             return '&amp;'
        return token