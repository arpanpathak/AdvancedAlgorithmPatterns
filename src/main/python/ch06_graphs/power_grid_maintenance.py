import heapq

def process_queries(
    c: int,
    connections: list[list[int]],
    queries: list[list[int]],
) -> list[int]:
    parent = list(range(c + 1))
    rank = [0] * (c + 1)

    def find(x: int) -> int:
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]

        return x

    def union(a: int, b: int) -> None:
        ra, rb = find(a), find(b)
        if ra == rb:
            return
        if rank[ra] < rank[rb]:
            parent[ra] = rb
        elif rank[ra] > rank[rb]:
            parent[rb] = ra
        else:
            parent[rb] = ra
            rank[ra] += 1

    for u, v in connections:
        union(u, v)

    heaps: dict[int, list[int]] = {}

    for station in range(1, c + 1):
        root = find(station)
        heaps.setdefault(root, []).append(station)
    for heap in heaps.values():
        heapq.heapify(heap)

    online = [True] * (c + 1)
    answers: list[int] = []

    for q_type, x in queries:
        if q_type == 2:
            online[x] = False
            continue

        if online[x]:
            answers.append(x)
            continue

        heap = heaps[find(x)]

        while heap and not online[heap[0]]:
            heapq.heappop(heap)
        answers.append(heap[0] if heap else -1)

    return answers
