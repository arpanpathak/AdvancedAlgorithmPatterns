def find_redundant_connection(edges: list[list[int]]) -> list[int]:
    """
    @param edges: tree + one extra edge
    @return:      the redundant edge
    """
    parent = list(range(1001))

    def find(x: int) -> int:
        if parent[x] != x:
            parent[x] = find(parent[x])      # path compression

        return parent[x]

    def union(x: int, y: int) -> bool:
        rx, ry = find(x), find(y)
        if rx == ry:
            return False                     # already connected: cycle
        parent[ry] = rx
        return True

    for u, v in edges:
        if not union(u, v):
            return [u, v]                    # the redundant edge

    return []
