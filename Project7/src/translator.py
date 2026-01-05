import sys
from pathlib import Path
import asm
import clean

arithmetic_commands = {
    "add": asm.add,
    "sub": asm.sub,
    "neg": asm.neg,
    "and": asm._and,
    "or": asm._or,
    "not": asm._not
}

compare_commands = {
    "eq": asm.eq,
    "gt": asm.gt,
    "lt": asm.lt,
}

base_seg = {
    "local": "LCL",
    "argument": "ARG",
    "this": "THIS",
    "that": "THAT"
}


def get_asm_code(code:str, file_name:str) -> str:
    '''
    Translate VM code to ASM code
    '''
    result = []
    for line in clean.get_clean_code_lines(code):
        instruction = line.split()
        if not instruction:
            continue
        cmd = instruction[0]
        if cmd in arithmetic_commands:
            result.append(arithmetic_commands[cmd])
        elif cmd in compare_commands:
            result.append(next(compare_commands[cmd]))
        elif cmd == "push":
            segment = instruction[1]
            index = instruction[2]
            if segment in base_seg:
                result.append(asm.get_push_base_seg(base_seg[segment], index))
            elif segment == "constant":
                result.append(asm.get_push_constant(index))
            elif segment == "temp":
                result.append(asm.get_push_temp(index))
            elif segment == "pointer":
                result.append(asm.get_push_pointer(index))
            elif segment == "static":
                result.append(asm.get_push_static(file_name, index))
            else:
                raise ValueError(f"unknown segment '{segment}' in instruction '{line}'")
        elif cmd == "pop":
            segment = instruction[1]
            index = instruction[2]
            if segment in base_seg:
                result.append(asm.get_pop_base_seg(base_seg[segment], index))
            elif segment == "temp":
                result.append(asm.get_pop_temp(index))
            elif segment == "pointer":
                result.append(asm.get_pop_pointer(index))
            elif segment == "static":
                result.append(asm.get_pop_static(file_name, index))
            else:
                raise ValueError(f"unknown segment '{segment}' in instruction '{line}'")
        else:
            raise ValueError(f"unknown command '{cmd}' in instruction '{line}'")
    return ''.join(result)


def main():
    '''
    Read in .vm file and output .asm file in the same directory
    '''
    if len(sys.argv) != 2:
        print("Usage assembler.py <filename.vm>", file = sys.stderr)
        sys.exit(2)

    file_path = Path(sys.argv[1])
    if file_path.suffix != ".vm":
        print("Error: filename must end with '.vm'", file = sys.stderr)
        sys.exit(2)
    if not file_path.exists():
        print(f"Error: file {file_path} not found", file = sys.stderr)
        sys.exit(2)

    text = file_path.read_text(encoding="utf-8")
    asm_code = get_asm_code(text, file_path.stem)
    out_path = file_path.with_suffix(".asm")
    out_path.write_text(asm_code, encoding="utf-8")


if __name__ == "__main__":
    main()