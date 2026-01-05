'''
Read in a .asm file and produce a .hack file in the same directory
'''

import sys
from pathlib import Path
from clean import get_clean_code_lines
from table import PREDEFINED_SYMBOLS, COMP, DEST, JUMP

class Assembler:
    '''
    Translate .asm string to .hack string
    '''
    A_SYMBOL = '@'
    
    def __init__(self) -> None:
        """Initialize per-instance symbol table and next variable address.

        This ensures multiple Assembler instances (or repeated runs with the
        same instance) don't share mutable state.
        """
        # copy predefined symbols into an instance symbol table
        self.symbol_table: dict[str, int] = dict(PREDEFINED_SYMBOLS)
        # next RAM address to allocate for variables
        self.next_variable_address: int = 16


    def get_clean_code_and_symbol_table(self, text: str) -> list[str]:
        '''
        Get all (label) in codes and put in symbol_table.
        Return a cleaning code list with out label definition.
        '''
        codes = get_clean_code_lines(text)
        # reset symbol table and variable allocation for each assembly run
        self.symbol_table = dict(PREDEFINED_SYMBOLS)
        self.next_variable_address = 16
        clean_codes = []
        rom_addr = 0
        for code in codes:
            if code.startswith('(') and code.endswith(')'):
                symbol = code[1:-1]
                if symbol and symbol not in self.symbol_table:
                    self.symbol_table[symbol] = rom_addr
            else:
                clean_codes.append(code)
                rom_addr += 1

        return clean_codes


    def parse_a_instruction(self, instruction: str) -> str:
        '''
        Parse A-Instruction
        Get a line of asm code
        Return a line of hack code
        '''
        symbol = instruction[1:] # remove '@'
        address = 0
        if symbol.isdigit():
            address = int(symbol)
        else:
            if symbol in self.symbol_table:
                address = self.symbol_table[symbol]
            else:
                # a new symbol, give it a new RAM address
                self.symbol_table[symbol] = self.next_variable_address
                address = self.next_variable_address
                self.next_variable_address += 1
        return format(address, '016b')


    def parse_c_instruction(self, instruction: str) -> str:
        '''
        Parse C-Instruction
        Get a line of asm code
        Return a line of hack code
        '''
        dest = None
        comp = instruction
        jump = None

        if '=' in instruction:
            parts = instruction.split('=')
            dest = parts[0].strip()
            comp = parts[1].strip()

        if ';' in comp:
            parts = comp.split(';')
            comp = parts[0].strip()
            jump = parts[1].strip()

        if comp not in COMP:
            raise ValueError(f"unknow comp symbol '{comp}' in instruction '{instruction}'")

        if dest not in DEST:
            raise ValueError(f"unknow dest symbol '{dest}' in instruction '{instruction}'")

        if jump not in JUMP:
            raise ValueError(f"unknow jump symbol '{jump}' in instruction '{instruction}'")

        return "111" + COMP[comp] + DEST[dest] + JUMP[jump]


    def get_hack_code(self, text: str) -> str:
        '''
        Translate code line by line
        '''
        hack_codes = []
        codes = self.get_clean_code_and_symbol_table(text)
        for code in codes:
            if code[0] == self.A_SYMBOL:
                hack_codes.append(self.parse_a_instruction(code))
            else:
                hack_codes.append(self.parse_c_instruction(code))
        return '\n'.join(hack_codes)


def main():
    '''
    Read in .asm file and output .hack file in the same directory
    '''
    if len(sys.argv) != 2:
        print("Usage assembler.py <filename.asm>", file = sys.stderr)
        sys.exit(2)

    file_path = Path(sys.argv[1])
    if file_path.suffix != ".asm":
        print("Error: filename must end with '.asm'", file = sys.stderr)
        sys.exit(2)
    if not file_path.exists():
        print(f"Error: file {file_path} not found", file = sys.stderr)
        sys.exit(2)

    text = file_path.read_text(encoding="utf-8")
    translater = Assembler()
    hack_code = translater.get_hack_code(text)
    out_path = file_path.with_suffix(".hack")
    out_path.write_text(hack_code, encoding="utf-8")


if __name__ == "__main__":
    main()
