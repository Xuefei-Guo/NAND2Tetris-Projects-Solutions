//addr initialization
@SCREEN
D=A
@addr
M=D


(START)
// get keyboard status
@KBD
D=M

// if any key press, jump to BLACK
@BLACK
D;JNE

// else, jump to WHITE
@WHITE
0;JMP


//Fill SCREEN with black
(BLACK)
// check keyboard. if no key pressed, jump to WHITE
@KBD
D=M
@START
D;JEQ

// check if reach the end of screen
@addr
D=M
@KBD
D=D-A
@START
D;JEQ

// black screen point stored in addr
@addr
A=M
M=-1

// next screen point
@addr
M=M+1

//Loop
@BLACK
0;JMP

//Clear screen with white
(WHITE)
// check keyboard, if any key pressed, jump to BLACK
@KBD
D=M
@START
D;JNE

//check if reach the start of screen
@addr
D=M
@SCREEN
D=D-A
@START
D;JEQ

// white screen point stored in addr-1
@addr
M=M-1
A=M
M=0

//Loop
@WHITE
0;JMP







