Project8 Full-Scale VM Translator

1. Read in a sampleName.vm file and produce a sampleName.asm file.
The .asm file is placed in the same directory as the source .vm file.
2. Read in a directory which contains (>= 1) .vm file and Sys.vm. Produce a single .asm file.
The .asm file is placed in the above directory and have the same name as the directory.

1. Don't need compile

2. How to Run:
    - Usage
        Run the command line in the project root directory
        python src/translator.py filepath.vm
        python src/translator.py directorypath --bootstrap
    - Absolute file path example: 
        - python src/translator.py /Users/username/Projects/UserNameProject7/test/samplefile.vm
        - python src/translator.py /Users/username/Projects/UserNameProject7/test/sampledir --bootstrap
    - Relative file path example: 
        - python src/translator.py test/samplefile.vm
        - python src/translator.py test/sampledir --bootstrap

3. Have tested this translator on BasicLoop, FibonacciSeries, SimpleFunction, FibonacciElement, StaticsTest.