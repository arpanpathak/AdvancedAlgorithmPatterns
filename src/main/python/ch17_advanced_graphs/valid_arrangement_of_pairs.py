from collections import defaultdict

def valid_arrangement(pairs: list[list[int]]) -> list[list[int]]:
    graph: dict[int, list[int]] = defaultdict(list)
    degree: dict[int, int] = defaultdict(int)

    for u, v in pairs:
        graph[u].append(v)
        degree[u] += 1
        degree[v] -= 1

    start = next((node for node, diff in degree.items() if diff == 1), pairs[0][0])

    stack = [start]
    itinerary: list[int] = []

    while stack:
        current = stack[-1]
        if graph[current]:
            stack.append(graph[current].pop())
        else:
            itinerary.append(stack.pop())

    return [[itinerary[i + 1], itinerary[i]] for i in range(len(itinerary) - 2, -1, -1)]
