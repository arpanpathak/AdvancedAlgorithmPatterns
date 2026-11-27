def first_bad_version(n: int, is_bad: callable) -> int:
    """
    @param n:      the total number of versions, numbered 1..n
    @param is_bad: the oracle API; is_bad(v) is True iff v is bad
    @return:       the first version that is bad
    """
    start, end = 1, n

    while start < end:
        mid = start + (end - start) // 2
        if is_bad(mid):
            end = mid            # mid is bad -> first bad is at or before mid
        else:
            start = mid + 1      # mid is good -> first bad is strictly after mid

    return start
