'''
Clear the leading white spaces and blank lines of a multiple line string
Return a list of clean code lines
'''


def clear_comments(text: str) -> str:
    '''
    Clean the comments of a multiple line string

    Input:
        text: str -- a multiple line string
    Return:
        str -- cleaned string
    '''
    # clean comments // and /**/
    text_length = len(text)
    char_index = 0
    char_list_without_comments = []
    # char is in block comments /**/
    in_block = False
    # char is in line comments //
    in_line = False

    while char_index < text_length:
        char = text[char_index]
        next_char = text[char_index+1] if char_index+1 < text_length else ""

        if in_block:
            # if in comment block, check if the block ends
            if char == '*' and next_char == '/':
                # if the block ends, jump the sign
                char_index += 2
                in_block = False
            else:
                # if the block doesn't end, jump the comment char
                char_index += 1
            continue

        if in_line:
            # if in comment line, check if the line ends
            if char == '\n':
                in_line = False
                char_list_without_comments.append(char)
            char_index += 1
            continue
        # check if meet a comment block
        if char == '/' and next_char == '*':
            in_block = True
            char_index += 2
            continue
        # check if meet a comment line
        if char == '/' and next_char == '/':
            in_line = True
            char_index += 2
            continue
        # add char which is not comment
        char_list_without_comments.append(char)
        char_index += 1
    return "".join(char_list_without_comments)


def clear_leading_white_spaces_and_blank_lines(text: str) -> list[str]:
    """
    Clear the leading white spaces and blank lines of a multiple line string
    Return a list of clean code lines

    Input:
        text: str -- a multiple line string
    
    Return:
        str -- cleaned string
    """
    cleaned_lines = []
    lines = text.splitlines(keepends=False)
    for line in lines:
        # clean leading white spaces and tabs
        cleaned_line = line.lstrip(" \t")
        if not cleaned_line:
            # clean blank lines
            continue
        else:
            cleaned_lines.append(cleaned_line)
    return cleaned_lines

def get_clean_code_lines(text: str) -> list[str]:
    '''
    Clear the comments, leading white spaces and blank line of a nultiple line string.
    Return a list of clean code lines

    Input:
        text: str -- a multiple line string
    
    Return:
        list if string
    '''
    without_comments = clear_comments(text)
    return clear_leading_white_spaces_and_blank_lines(without_comments)
