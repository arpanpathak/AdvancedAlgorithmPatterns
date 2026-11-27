class UnionFind:
    def __init__(self):
        self.parent = {}
        self.rank = {}

    def add(self, x):
        if x not in self.parent:
            self.parent[x] = x
            self.rank[x] = 0

    def find(self, x):
        if self.parent[x] != x:
            self.parent[x] = self.find(self.parent[x])   # path compression

        return self.parent[x]

    def union(self, x, y):
        rx, ry = self.find(x), self.find(y)
        if rx == ry:
            return
        if self.rank[rx] < self.rank[ry]:
            self.parent[rx] = ry
        elif self.rank[rx] > self.rank[ry]:
            self.parent[ry] = rx
        else:
            self.parent[ry] = rx
            self.rank[rx] += 1

def accounts_merge(accounts: list[list[str]]) -> list[list[str]]:
    """
    @param accounts: [name, email...] lists
    @return:        merged accounts with sorted unique emails
    """
    uf = UnionFind()
    email_to_name = {}

    for name, *emails in accounts:
        for email in emails:
            email_to_name[email] = name
            uf.add(email)
            uf.union(emails[0], email)      # link this account's emails

    groups = {}

    for email in email_to_name:
        groups.setdefault(uf.find(email), []).append(email)

    return [[email_to_name[emails[0]], *sorted(emails)] for emails in groups.values()]
