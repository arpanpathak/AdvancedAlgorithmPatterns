def longest_path(parent: list[int], s: str) -> int:
    """
    @param parent: parent array (-1 = root)
    @param s:      node characters
    @return:       longest path with differing adjacent chars
    """
    children = [[] for _ in range(len(parent))]

    for i in range(1, len(parent)):
        children[parent[i]].append(i)

    best = 1

    def dfs(node: int) -> int:
        nonlocal best
        max_depth = 1

        for child in children[node]:
            child_depth = dfs(child)

            if s[child] != s[node]:
                best = max(best, max_depth + child_depth)
                max_depth = max(max_depth, child_depth + 1)

        return max_depth

    dfs(0)
    return best
