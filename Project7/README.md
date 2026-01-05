Project7 VM Translator
The implementation of the stack arithmetic and memory access commands of the VM language.
Read in a .vm file and produce a .asm file.
The .asm file is placed in the same directory as the source .vm file.

1. Don't need compile

2. How to Run:
    - Usage
        Run the command line in the project root directory
        python src/translator.py <filepath.vm>
    - Absolute file path example: /Users/username/Projects/UserNameProject7/test/samplefile.vm
    - Relative file path example: test/samplefile.vm

3. Have tested this translator on SimpleAdd, StackTest, BasicTest, PointerTest, and StaticTest.