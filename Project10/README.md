**Project 10 -- Compiler part 1**

A tokenizer and parser for the Jack compiler.

- **Usage**: in the root dir
    ```zsh
    python src/Analyzer.py [dir_name | *.jack]
    ```
    Example:
    ```zsh
    python src/Analyzer.py test
    //OR
    python src/Analyzer.py test/ArrayTest/Main.jack
    ```
- The above command will generate the XxxT.xml and Xxx.xml files in the same location.
- I have test the analyzer using all the provided programs. All of them passed the TextComparer test. Original supplied files are put in the "test/\*\*\*/correct" directory. My generated files are put in the "test/\*\*\*".

