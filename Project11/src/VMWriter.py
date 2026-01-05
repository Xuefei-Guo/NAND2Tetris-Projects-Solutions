class VMWriter:
    """
    Writes VM commands to an output file.
    """
    def __init__(self, output_file):
        self.output = open(output_file, 'w')

    def close(self):
        self.output.close()

    def _write(self, text):
        self.output.write(text + '\n')

    def write_push(self, segment, index):
        """
        segment: 'constant', 'argument', 'local', 'static', 'this', 'that', 'pointer', 'temp'
        """
        self._write(f"push {segment} {index}")

    def write_pop(self, segment, index):
        """
        segment: 'argument', 'local', 'static', 'this', 'that', 'pointer', 'temp'
        """
        self._write(f"pop {segment} {index}")

    def write_arithmetic(self, command):
        """
        command: 'add', 'sub', 'neg', 'eq', 'gt', 'lt', 'and', 'or', 'not'
        """
        self._write(command)

    def write_label(self, label):
        self._write(f"label {label}")

    def write_goto(self, label):
        self._write(f"goto {label}")

    def write_if(self, label):
        self._write(f"if-goto {label}")

    def write_call(self, name, n_args):
        self._write(f"call {name} {n_args}")

    def write_function(self, name, n_locals):
        self._write(f"function {name} {n_locals}")

    def write_return(self):
        self._write("return")