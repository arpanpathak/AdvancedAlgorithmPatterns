def min_window(s1: str, s2: str) -> str:
    """
    @param s1: haystack
    @param s2: needle (subsequence)
    @return:   shortest window or ""
    """
    if len(s2) > len(s1):
        return ""

    min_start = -1
    min_length = float("inf")
    i = j = 0

    while i < len(s1):
        if s1[i] == s2[j]:
            j += 1

            if j == len(s2):
                end = i
                j -= 1

                while j >= 0:
                    if s1[i] == s2[j]:
                        j -= 1
                    i -= 1

                i += 1
                j = 0

                if end - i + 1 < min_length:
                    min_length = end - i + 1
                    min_start = i

        i += 1

    return "" if min_start == -1 else s1[min_start:min_start + min_length]
