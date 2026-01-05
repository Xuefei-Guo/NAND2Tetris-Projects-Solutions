import sys
import os
from pathlib import Path
from Tokenizer import Tokenizer
from Parser import Parser


def analyze_file(input_file):
    """Analyze a .jack file to produce token and parse XML outputs."""
    print(f"Analyzing {input_file}...")
    # Generate Tokenizer Output (XxxT.xml)
    tokenizer = Tokenizer(input_file)
    token_out = str(input_file).replace('.jack', 'T.xml')
    with open(token_out, 'w') as f:
        f.write('<tokens>\n')
        while tokenizer.has_more_tokens():
            val = tokenizer.token
            tag = tokenizer.tag
            f.write(f'<{tag}> {val} </{tag}>\n')
            tokenizer.next()
        f.write('</tokens>\n')
    print(f"Generated {token_out}")

    # Generate Parser Output (Xxx.xml)
    tokenizer = Tokenizer(input_file)
    parser_out = str(input_file).replace('.jack', '.xml')
    parser = Parser(tokenizer, parser_out)
    if tokenizer.has_more_tokens():
        parser.class_structure()
    parser.close()
    
    print(f"Generated {parser_out}")


def main():
    if len(sys.argv) != 2:
        print("Usage: python Analyzer.py <file.jack | directory>")
        return
 
    path = Path(sys.argv[1])

    if path.is_dir():
        for f in path.rglob("*.jack"):
            analyze_file(f)
    elif path.is_file():
        if path.suffix == '.jack':
            analyze_file(path)
        else:
            print("Please provide a .jack file.")
    else:
        print("Invalid path")

if __name__ == "__main__":
    main()