def exclusive_time(n: int, logs: list[str]) -> list[int]:
    """
    @param n:    function count
    @param logs: execution logs
    @return:     exclusive time per function
    """
    result = [0] * n
    stack = []
    prev = 0

    for log in logs:
        fid, typ, t = log.split(":")
        fid, t = int(fid), int(t)

        if typ == "start":
            if stack:
                result[stack[-1]] += t - prev
            stack.append(fid)
            prev = t
        else:
            result[fid] += t - prev + 1
            stack.pop()
            prev = t + 1

    return result
