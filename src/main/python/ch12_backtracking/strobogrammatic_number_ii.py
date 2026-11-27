def find_strobogrammatic(n: int) -> list[str]:
    """
    @param n: target length
    @return:  all length-n strobogrammatic numbers
    """
    pairs = [("0", "0"), ("1", "1"), ("6", "9"), ("8", "8"), ("9", "6")]

    def generate(length: int) -> list[str]:
        if length == 0:
            return [""]
        if length == 1:
            return ["0", "1", "8"]

        result = []

        for left, right in pairs:
            if length == n and left == "0":
                continue

            for inner in generate(length - 2):
                result.append(left + inner + right)

        return result

    return generate(n)
