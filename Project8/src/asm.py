from functools import partial

# ========== Arithmetic / Boolean Commands ==========
prefix_common = "@SP\nAM=M-1\nD=M\nA=A-1\n"

add = prefix_common + "M=D+M\n"
sub = prefix_common + "M=M-D\n"
_and = prefix_common + "M=D&M\n"
_or = prefix_common + "M=D|M\n"

neg = "@SP\nA=M-1\nM=-M\n"
_not = "@SP\nA=M-1\nM=!M\n"

compare_common = prefix_common + "D=M-D\nM=-1\n@{0}\nD;{1}\n@SP\nA=M-1\nM=0\n({0})\n"


def compare_str(label, command):
    '''Generator of cmompare commands, avoiding label repetation'''
    ctr = 0
    while True:
        yield compare_common.format(f"{label}_END{ctr}", f"{command}")
        ctr += 1

eq = compare_str("EQ", "JEQ")
lt = compare_str("LT", "JLT")
gt = compare_str("GT", "JGT")


# ========== push commands ==========
push_D = "@SP\nAM=M+1\nA=A-1\nM=D"

# LCL/ARG/THIS/THAT
def get_push_base_seg(seg, index):
    '''push LCL/ARG/THIS/THAT segment'''
    return f"@{seg}\nD=M\n@{index}\nA=D+A\nD=M\n{push_D}\n"


def get_push_static(file, index):
    '''push static segment'''
    return f"@{file}.{index}\nD=M\n{push_D}\n"

def get_push_temp(index):
    '''push temp segment'''
    return f"@{5+int(index)}\nD=A\nD=M\n{push_D}\n"

def get_push_pointer(index):
    '''push pointer segment'''
    return f"@{"THIS" if int(index)==0 else "THAT"}\nD=M\n{push_D}\n"


def get_push_constant(value):
    '''push constant segment'''
    return f"@{value}\nD=A\n{push_D}\n"


# ========== pop commands ==========
pop_D = "@SP\nAM=M-1\nD=M"

# LCL/ARG/THIS/THAT
def get_pop_base_seg(seg, index):
    '''pop LCL/ARG/THIS/THAT segment'''
    return f"@{index}\nD=A\n@{seg}\nD=D+M\n@R13\nM=D\n{pop_D}\n@R13\nA=M\nM=D\n"


def get_pop_static(file, index):
    '''pop static segment'''
    return f"{pop_D}\n@{file}.{index}\nM=D\n"

def get_pop_temp(index):
    '''pop temp segment'''
    return f"@{5+int(index)}\nD=A\n@R13\nM=D\n{pop_D}\n@R13\nA=M\nM=D\n"

def get_pop_pointer(index):
    '''pop pointer segment'''
    return f"{pop_D}\n@{"THIS" if int(index)==0 else "THAT"}\nM=D\n"


# ========== Program Flow ==========
def get_label(func_name, label):
    '''label command'''
    if func_name:
        return f"({func_name}_{label})\n"
    return f"({label})\n"


def get_goto(func_name, label):
    '''goto command'''
    if func_name:
        return f"@{func_name}_{label}\n0;JMP\n"
    return f"@{label}\n0;JMP\n"


def get_if_goto(func_name, label):
    '''if-goto command'''
    if func_name:
        return f"{pop_D}\n@{func_name}_{label}\nD;JNE\n"
    return f"{pop_D}\n@{label}\nD;JNE\n"


# ========== Function ==========
def get_function(func_name, n_vars):
    '''function command'''
    result = [f"({func_name})\n"]
    for _ in range(int(n_vars)):
        result.append(get_push_constant('0'))
    return "".join(result)


def get_call(func_name, n_args, return_label):
    '''call command'''
    result = []
    # push return address
    result.append(f"@{return_label}\nD=A\n{push_D}\n")
    # push LCL
    result.append("@LCL\nD=M\n" + push_D + "\n")
    # push ARG
    result.append("@ARG\nD=M\n" + push_D + "\n")
    # push THIS
    result.append("@THIS\nD=M\n" + push_D + "\n")
    # push THAT
    result.append("@THAT\nD=M\n" + push_D + "\n")
    # ARG = SP - n_args -5
    result.append(f"@SP\nD=M\n@{int(n_args) + 5}\nD=D-A\n@ARG\nM=D\n")
    # LCL = SP
    result.append("@SP\nD=M\n@LCL\nM=D\n")
    # goto func_name
    result.append(f"@{func_name}\n0;JMP\n")
    # (return address)
    result.append(f"({return_label})\n")
    return "".join(result)


def get_return():
    '''return command'''
    result = []
    # R13 = LCL
    result.append("@LCL\nD=M\n@R13\nM=D\n")
    # R14 = *(R13-5)
    result.append("@5\nA=D-A\nD=M\n@R14\nM=D\n")
    # *ARG = pop()
    result.append(f"{pop_D}\n@ARG\nA=M\nM=D\n")
    # SP = ARG + 1
    result.append("@ARG\nD=M+1\n@SP\nM=D\n")
    # THAT = *(R13-1)
    result.append("@R13\nAM=M-1\nD=M\n@THAT\nM=D\n")
    # THIS = *(R13-2)
    result.append("@R13\nAM=M-1\nD=M\n@THIS\nM=D\n")
    # ARG = *(R13-3)
    result.append("@R13\nAM=M-1\nD=M\n@ARG\nM=D\n")
    # LCL = *(R13-4)
    result.append("@R13\nAM=M-1\nD=M\n@LCL\nM=D\n")
    # goto RET
    result.append("@R14\nA=M\n0;JMP\n")
    return "".join(result)


def get_bootstrap():
    return "@256\nD=A\n@SP\nM=D\n" + get_call("Sys.init", 0, "RET_SYS_INIT")