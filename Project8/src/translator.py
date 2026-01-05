import argparse
import sys
from pathlib import Path
import asm
import clean

class Translator:
    '''
    Translate VM code to ASM code
    '''

    def __init__(self):
        self.arithmetic_commands = {
            "add": asm.add,
            "sub": asm.sub,
            "neg": asm.neg,
            "and": asm._and,
            "or": asm._or,
            "not": asm._not,
            "eq": lambda: next(asm.eq),
            "gt": lambda: next(asm.gt),
            "lt": lambda: next(asm.lt),
        }
        self.base_seg = {
            "local": "LCL",
            "argument": "ARG",
            "this": "THIS",
            "that": "THAT"
        }
        self.result = []
        self.cur_func = ""
        self.cur_file = ""
        self.call_id = 0


    def add_code(self, code:str, file_name:str) -> str:
        '''
        Translate VM code to ASM code
        '''
        self.cur_file = file_name
        for line in clean.get_clean_code_lines(code):
            instruction = line.split()
            if not instruction:
                continue
            cmd = instruction[0]
            if cmd in self.arithmetic_commands:
                self.result.append(self.arithmetic_commands[cmd]() if callable(self.arithmetic_commands[cmd]) else self.arithmetic_commands[cmd])
            elif cmd == "push":
                segment = instruction[1]
                index = instruction[2]
                if segment in self.base_seg:
                    self.result.append(asm.get_push_base_seg(self.base_seg[segment], index))
                elif segment == "constant":
                    self.result.append(asm.get_push_constant(index))
                elif segment == "temp":
                    self.result.append(asm.get_push_temp(index))
                elif segment == "pointer":
                    self.result.append(asm.get_push_pointer(index))
                elif segment == "static":
                    self.result.append(asm.get_push_static(self.cur_file, index))
                else:
                    raise ValueError(f"unknown segment '{segment}' in instruction '{line}'")
            elif cmd == "pop":
                segment = instruction[1]
                index = instruction[2]
                if segment in self.base_seg:
                    self.result.append(asm.get_pop_base_seg(self.base_seg[segment], index))
                elif segment == "temp":
                    self.result.append(asm.get_pop_temp(index))
                elif segment == "pointer":
                    self.result.append(asm.get_pop_pointer(index))
                elif segment == "static":
                    self.result.append(asm.get_pop_static(self.cur_file, index))
                else:
                    raise ValueError(f"unknown segment '{segment}' in instruction '{line}'")
            elif cmd == "label":
                label = instruction[1]
                self.result.append(asm.get_label(self.cur_func, label))
            elif cmd == "goto":
                label = instruction[1]
                self.result.append(asm.get_goto(self.cur_func, label))
            elif cmd == "if-goto":
                label = instruction[1]
                self.result.append(asm.get_if_goto(self.cur_func, label))
            elif cmd == "function":
                func_name = instruction[1]
                n_vars = int(instruction[2])
                self.cur_func = func_name
                self.result.append(asm.get_function(func_name, n_vars))
            elif cmd == "call":
                func_name = instruction[1]
                n_args = int(instruction[2])
                return_label = f"{self.cur_func}_ret.{self.call_id}"
                self.call_id += 1
                self.result.append(asm.get_call(func_name, n_args, return_label))
            elif cmd == "return":
                self.result.append(asm.get_return())
            else:
                raise ValueError(f"unknown command '{cmd}' in instruction '{line}'")
        return ''.join(self.result)
    

    def add_bootstrap(self):
        '''
        Add bootstrap code that calls Sys.init
        '''
        self.result.append(asm.get_bootstrap())


def main():
    '''
    Read in .vm file and output .asm file in the same directory
    '''
    ap = argparse.ArgumentParser(description=".vm to .asm Translator")
    ap.add_argument("path", help=".vm file path or directory containing .vm files")
    ap.add_argument("--bootstrap", action="store_true", help="include bootstrap that calls Sys.init")
    args = ap.parse_args()

    path = Path(args.path)
    vms = []
    out_path = ""
    if path.is_dir():
        for file_path in path.glob("*.vm"):
            vms.append(file_path)
        if not vms:
            print("No .vm files found in directory.")
            sys.exit(1)
        out_path = path / (path.stem + ".asm")
    elif path.is_file() and path.suffix == ".vm":
        vms.append(path)
        out_path = path.with_suffix(".asm")
    else:
        print("Error: Input path is not a .vm file or directory containing .vm files.")
        sys.exit(1)

    translator = Translator()
    if args.bootstrap:
        translator.add_bootstrap()
    for file_path in vms:
        text = file_path.read_text(encoding="utf-8")
        translator.add_code(text, file_path.stem)
    asm_code = ''.join(translator.result)
    out_path.write_text(asm_code, encoding="utf-8")


if __name__ == "__main__":
    main()