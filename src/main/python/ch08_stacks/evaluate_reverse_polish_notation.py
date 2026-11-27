def eval_rpn(tokens: list[str]) -> int:
    """
    @param tokens: RPN tokens (integers and operators)
    @return:       the evaluated result
    """
    stack = []

    for t in tokens:
        if t in "+-*/":
            op2 = stack.pop()                # second operand was pushed later
            op1 = stack.pop()
            if t == "+":
                stack.append(op1 + op2)
            elif t == "-":
                stack.append(op1 - op2)
            elif t == "*":
                stack.append(op1 * op2)
            else:
                stack.append(int(op1 / op2)) # int() truncates toward zero (// would floor)
        else:
            stack.append(int(t))

    return stack[0]
