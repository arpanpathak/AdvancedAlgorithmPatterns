import heapq

def find_maximized_capital(k: int, w: int, profits: list[int], capital: list[int]) -> int:
    """
    @param k:       max number of projects
    @param w:       starting capital
    @param profits: profit[i] for project i
    @param capital: capital[i] required by project i
    @return:        maximum capital after at most k projects
    """
    projects = sorted(zip(capital, profits))        # gate: sorted by capital
    max_heap = []                                   # ranking: by profit (negated)

    current = w
    i = 0

    for _ in range(k):
        while i < len(projects) and projects[i][0] <= current:
            heapq.heappush(max_heap, -projects[i][1])   # newly affordable -> heap
            i += 1
        if not max_heap:
            break                                   # nothing affordable: stop
        current += -heapq.heappop(max_heap)         # most profitable affordable

    return current
