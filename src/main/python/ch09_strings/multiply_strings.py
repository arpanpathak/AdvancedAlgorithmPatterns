def multiply(num1: str, num2: str) -> str:
    """
    @param num1: first number
    @param num2: second number
    @return:     product string
    """
    if num1 == "0" or num2 == "0":
        return "0"

    result = [0] * (len(num1) + len(num2))

    for i in range(len(num1) - 1, -1, -1):
        for j in range(len(num2) - 1, -1, -1):
            product = int(num1[i]) * int(num2[j])
            total = product + result[i + j + 1]

            result[i + j + 1] = total % 10
            result[i + j] += total // 10

    out = "".join(map(str, result)).lstrip("0")
    return out or "0"
