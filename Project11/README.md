**Project 11 -- Jack Compiler**

Compile .jack files to .vm files.

- **Usage**: in the root dir
    ```zsh
    python src/Compiler.py [dir_name | *.jack]
    ```
    Example:
    ```zsh
    python src/Compiler.py test
    //OR
    python src/Compiler.py test/Seven/Main.jack
    ```
- The above command will generate the .vm files in the same location.
- I have test the compiler using all the provided test programs according to their instructions. All of them passed the test.

