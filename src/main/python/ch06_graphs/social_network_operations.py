def process_social_network(ops: list[tuple[str, str, str]]) -> list[bool]:
    q = len(ops)
    if q == 0:
        return []

    id_map: dict[str, int] = {}

    def get_id(name: str) -> int:
        if name not in id_map:
            id_map[name] = len(id_map)

        return id_map[name]

    tree: list[list[tuple[int, int]]] = [[] for _ in range(4 * q)]
    queries: list[tuple[int, int] | None] = [None] * q
    active_since: dict[tuple[int, int], int] = {}

    def add_interval(node: int, l: int, r: int, ql: int, qr: int, edge: tuple[int, int]) -> None:
        if ql > r or qr < l:
            return
        if ql <= l and r <= qr:
            tree[node].append(edge)
            return
        mid = (l + r) // 2
        add_interval(node * 2, l, mid, ql, qr, edge)
        add_interval(node * 2 + 1, mid + 1, r, ql, qr, edge)

    for t, (op_type, a, b) in enumerate(ops):
        u, v = get_id(a), get_id(b)
        edge = (u, v) if u < v else (v, u)

        if op_type == "friend":
            active_since.setdefault(edge, t)
        elif op_type == "unfriend":
            start = active_since.pop(edge, None)
            if start is not None and start <= t - 1:
                add_interval(1, 0, q - 1, start, t - 1, edge)
        else:
            queries[t] = (u, v)

    for edge, start in active_since.items():
        add_interval(1, 0, q - 1, start, q - 1, edge)

    n = len(id_map)
    parent = list(range(n))
    size = [1] * n
    history: list[tuple[int, int]] = []
    answers: list[bool] = []

    def find(x: int) -> int:
        while parent[x] != x:
            x = parent[x]

        return x

    def union(u: int, v: int) -> None:
        ru, rv = find(u), find(v)
        if ru == rv:
            return
        if size[ru] < size[rv]:
            ru, rv = rv, ru
        parent[rv] = ru
        size[ru] += size[rv]
        history.append((rv, ru))

    def rollback(checkpoint: int) -> None:
        while len(history) > checkpoint:
            child, root = history.pop()
            parent[child] = child
            size[root] -= size[child]

    def dfs(node: int, l: int, r: int) -> None:
        checkpoint = len(history)

        for u, v in tree[node]:
            union(u, v)

        if l == r:
            query = queries[l]
            if query is not None:
                answers.append(find(query[0]) == find(query[1]))
        else:
            mid = (l + r) // 2
            dfs(node * 2, l, mid)
            dfs(node * 2 + 1, mid + 1, r)

        rollback(checkpoint)

    dfs(1, 0, q - 1)
    return answers
