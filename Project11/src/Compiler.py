import sys
from pathlib import Path
from Tokenizer import Tokenizer
from CompileEngine import CompileEngine


def compile_file(input_file):
    """Compile a single .jack file into VM code."""
    # Generate Parser Output (Xxx.xml)
    tokenizer = Tokenizer(input_file)
    compile_out = str(input_file).replace('.jack', '.vm')
    compile_engine = CompileEngine(tokenizer, compile_out)
    if tokenizer.has_more_tokens():
        compile_engine.class_structure()
    compile_engine.close()
    
    print(f"Generated {compile_out}")


def main():
    if len(sys.argv) != 2:
        print("Usage: python Compiler.py <file.jack | directory>")
        return
 
    path = Path(sys.argv[1])

    if path.is_dir():
        for f in path.rglob("*.jack"):
            compile_file(f)
    elif path.is_file():
        if path.suffix == '.jack':
            compile_file(path)
        else:
            print("Please provide a .jack file.")
    else:
        print("Invalid path")

if __name__ == "__main__":
    main()