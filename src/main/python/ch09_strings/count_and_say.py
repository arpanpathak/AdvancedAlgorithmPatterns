def count_and_say(n: int) -> str:
    """
    @param n: term index (1-based)
    @return:  the n-th count-and-say term
    """
    result = "1"

    for _ in range(n - 1):
        next_seq = []
        count = 1

        for i in range(1, len(result)):
            if result[i] == result[i - 1]:
                count += 1
            else:
                next_seq.append(str(count) + result[i - 1])
                count = 1
        next_seq.append(str(count) + result[-1])    # flush the final run
        result = "".join(next_seq)

    return result
