from functools import partial

# Arithmetic / Boolean Commands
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

eq = partial(compare_str, "EQ", "JEQ")()
lt = partial(compare_str, "LT", "JLT")()
gt = partial(compare_str, "GT", "JGT")()


# push commands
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
    return f"@R5\nD=A\n@{index}\nA=D+A\nD=M\n{push_D}\n"

def get_push_pointer(index):
    '''push pointer segment'''
    return f"@{"THIS" if index=='0' else "THAT"}\nD=M\n{push_D}\n"


def get_push_constant(value):
    '''push constant segment'''
    return f"@{value}\nD=A\n{push_D}\n"


# pop commands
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
    return f"@R5\nD=A\n@{index}\nD=D+A\n@R13\nM=D\n{pop_D}\n@R13\nA=M\nM=D\n"

def get_pop_pointer(index):
    '''pop pointer segment'''
    return f"{pop_D}\n@{"THIS" if index == '0' else "THAT"}\nM=D\n"
