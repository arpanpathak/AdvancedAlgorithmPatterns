def is_happy(n: int) -> bool:
    """
    @param n: input number
    @return:  true iff happy
    """
    def next_num(num: int) -> int:
        return sum(int(d) ** 2 for d in str(num))

    seen = set()

    while n != 1 and n not in seen:
        seen.add(n)
        n = next_num(n)

    return n == 1
