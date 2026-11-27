class DSU:
    def __init__(self, n):
        self.parent = list(range(n))
        self.size = [1] * n
        self.components = n

    def find(self, i):
        while self.parent[i] != i:
            self.parent[i] = self.parent[self.parent[i]]   # path halving
            i = self.parent[i]

        return i

    def union(self, i, j):
        ri, rj = self.find(i), self.find(j)
        if ri == rj:
            return False
        if self.size[ri] < self.size[rj]:
            ri, rj = rj, ri
        self.parent[rj] = ri
        self.size[ri] += self.size[rj]
        self.components -= 1
        return True

def solve(n, all_edges, removals):
    dsu = DSU(n)
    removed = {(u, v) for u, v, _ in removals}

    for u, v, _ in all_edges:
        if (u, v) not in removed and (v, u) not in removed:
            dsu.union(u, v)
    result = [0] * len(removals)

    for i in range(len(removals) - 1, -1, -1):
        u, v, _ = removals[i]
        result[i] = dsu.components
        dsu.union(u, v)

    return result
