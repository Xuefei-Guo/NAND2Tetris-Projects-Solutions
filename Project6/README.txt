Original README:
Project6 -- The Assembler
Language: Python

Read in a .asm file and produce a .hack file.
The .hack file is placed in the same directory as the source .asm file.

1. Don't need compile

2. How to Run:
    - Usage
        Run the command line in the project root directory
        python src/assembler.py <filepath.asm>
    - Absolute file path example: /Users/username/Projects/UserNameProject6/test/samplefile.asm
    - Relative file path example: test/samplefile.asm


3. Have tested this assembler on MaxL.asm, RectL.asm, PongL.asm, Add.asm, Max.asm, Rect.asm, Pong.asm and Mult.asm, Fill.asm of Project4

More Information:
1. I just modified one line code in clean.py from "cleaned_line = line.lstrip(" \t")" to "cleaned_line = line.strip(" \t")" to delete the trailing spaces of the code.
2. My Mult.asm and the Mult.hack that my original assembler generated are in /test.
