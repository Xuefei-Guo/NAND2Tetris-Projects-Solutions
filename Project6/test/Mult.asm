// Initialize R2
@2
M=0

// R3 counter, initialize using R1
@1
D=M
@3
M=D

(LOOP)
// If counter == 0, jump to END
@3
D=M
@END
D;JEQ

// R2 += R0
@0
D=M
@2
M=D+M

// Counter--
@3
M=M-1

//Loop
@LOOP
0;JMP

(END)
0;JMP