def longest_valid_parentheses(s: str) -> int:
    """
    @param s: parentheses string
    @return:  length of the longest valid substring
    """
    stack = [-1]                     # base before the first chain
    max_len = 0

    for i, c in enumerate(s):
        if c == "(":
            stack.append(i)          # push the index of '('
        else:
            stack.pop()              # match the last '(' (or drop the base)

            if not stack:
                stack.append(i)      # unmatched ')': new base, chain broken
            else:
                max_len = max(max_len, i - stack[-1])

    return max_len
