class DisjointSet:
    """@param n: number of people"""

    def __init__(self, n: int):
        self.parent = list(range(n))
        self.rank = [0] * n
        self.components = n

    def find(self, x: int) -> int:
        if self.parent[x] != x:
            self.parent[x] = self.find(self.parent[x])   # path compression

        return self.parent[x]

    def union(self, x: int, y: int) -> None:
        rx, ry = self.find(x), self.find(y)
        if rx == ry:
            return                                       # no merge
        if self.rank[rx] > self.rank[ry]:
            self.parent[ry] = rx
        elif self.rank[rx] < self.rank[ry]:
            self.parent[rx] = ry
        else:
            self.parent[ry] = rx
            self.rank[rx] += 1                           # tie
        self.components -= 1                             # one fewer component

def earliest_acq(logs: list[list[int]], n: int) -> int:
    """
    @param logs: [timestamp, x, y] friendship events
    @param n:    number of people
    @return:     earliest time everyone is connected, or -1
    """
    ds = DisjointSet(n)
    logs.sort(key=lambda log: log[0])                    # time order

    for time, x, y in logs:
        ds.union(x, y)
        if ds.components == 1:
            return time                                  # everyone connected

    return -1
