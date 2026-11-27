class BipartiteMatching:
    """@param num_jobs: jobs  @param num_workers: workers"""

    def __init__(self, num_jobs: int, num_workers: int):
        self.adj = [[] for _ in range(num_jobs)]
        self.match = [-1] * num_workers

    def add_edge(self, job: int, worker: int) -> None:
        self.adj[job].append(worker)

    def max_matching(self) -> int:
        """@return: maximum number of jobs that can be matched"""
        result = 0

        for job in range(len(self.adj)):
            visited = [False] * len(self.match)   # fresh per job attempt
            if self._can_match(job, visited):
                result += 1

        return result

    def _can_match(self, job: int, visited: list[bool]) -> bool:
        for worker in self.adj[job]:
            if not visited[worker]:
                visited[worker] = True
                # free worker, or the incumbent job can be reassigned
                if self.match[worker] == -1 or self._can_match(self.match[worker], visited):
                    self.match[worker] = job
                    return True

        return False
