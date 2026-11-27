def restore_ip_addresses(s: str) -> list[str]:
    """
    @param s: digit string
    @return:  all valid IP addresses obtainable by inserting dots
    """
    result = []
    path = []

    def dfs(i: int) -> None:
        if len(path) == 4:                   # four segments placed
            if i == len(s):                  # ...and all digits used: complete
                result.append(".".join(path))

            return                           # 4 segments but digits remain: prune

        for length in range(1, 4):           # segments are 1-3 digits
            if i + length <= len(s):
                seg = s[i:i + length]
                if (len(seg) > 1 and seg[0] == "0") or int(seg) > 255:
                    continue                 # leading zero or out of range
                path.append(seg)
                dfs(i + length)
                path.pop()                   # undo

    dfs(0)
    return result
