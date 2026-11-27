def shortest_way(source: str, target: str) -> int:
    """
    @param source: source string
    @param target: target string
    @return:       min subsequence copies or -1
    """
    if not set(target).issubset(set(source)):
        return -1

    count = 0
    ti = 0

    while ti < len(target):
        count += 1
        si = 0

        while ti < len(target) and si < len(source):
            if source[si] == target[ti]:
                ti += 1
            si += 1

    return count
