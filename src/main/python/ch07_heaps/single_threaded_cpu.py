import heapq

def get_order(tasks: list[list[int]]) -> list[int]:
    """
    @param tasks: tasks[i] = [enqueue_time, processing_time]
    @return:      order of task indices executed
    """
    all_tasks = sorted((enq, proc, i) for i, (enq, proc) in enumerate(tasks))
    ready = []                                         # (processingTime, index)
    result = []
    time = 0
    i = 0

    while i < len(all_tasks) or ready:
        while i < len(all_tasks) and all_tasks[i][0] <= time:   # sweep arrivals
            heapq.heappush(ready, (all_tasks[i][1], all_tasks[i][2]))
            i += 1

        if ready:
            proc, idx = heapq.heappop(ready)           # shortest waiting task
            time += proc
            result.append(idx)
        else:
            time = all_tasks[i][0]                     # idle: jump to next arrival

    return result
