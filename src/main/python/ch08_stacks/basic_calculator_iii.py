def calculate(s: str) -> int:
    """
    @param s: expression with + - * / ( ) and spaces
    @return:  the evaluated value
    """
    index = 0

    def evaluate() -> int:
        nonlocal index
        stack = []
        num = 0
        op = "+"

        while index < len(s):
            c = s[index]
            index += 1

            if c.isdigit():
                num = num * 10 + int(c)
            elif c == "(":
                num = evaluate()            # sub-expression -> a term
            elif c == ")":
                break
            elif c != " ":
                if op == "+": stack.append(num)
                elif op == "-": stack.append(-num)
                elif op == "*": stack.append(stack.pop() * num)
                else: stack.append(int(stack.pop() / num))
                op = c
                num = 0

        # flush the pending term
        if op == "+": stack.append(num)
        elif op == "-": stack.append(-num)
        elif op == "*": stack.append(stack.pop() * num)
        else: stack.append(int(stack.pop() / num))

        return sum(stack)

    return evaluate()
