from collections import deque

def calc_equation(equations: list[list[str]], values: list[float],
                  queries: list[list[str]]) -> list[float]:
    """
    @param equations: pairs defining ratios
    @param values:    a / b = values[i]
    @param queries:   x / y to evaluate
    @return:          answers, -1.0 if undeterminable
    """
    graph = {}

    for (u, v), val in zip(equations, values):
        graph.setdefault(u, {})[v] = val
        graph.setdefault(v, {})[u] = 1.0 / val

    def bfs(start: str, target: str) -> float:
        if start not in graph or target not in graph:
            return -1.0
        if start == target:
            return 1.0

        q = deque([(start, 1.0)])
        visited = {start}

        while q:
            node, product = q.popleft()
            if node == target:
                return product
            for nxt, weight in graph[node].items():
                if nxt not in visited:
                    visited.add(nxt)
                    q.append((nxt, product * weight))

        return -1.0

    return [bfs(u, v) for u, v in queries]
