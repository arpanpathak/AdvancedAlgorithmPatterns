def max_profit_assignment(difficulty: list[int], profit: list[int], worker: list[int]) -> int:
    """
    @param difficulty: task difficulties
    @param profit:     task profits
    @param worker:     worker abilities
    @return:           max total profit
    """
    tasks = sorted(zip(difficulty, profit))
    worker.sort()

    idx = best = total = 0

    for ability in worker:
        while idx < len(tasks) and tasks[idx][0] <= ability:
            best = max(best, tasks[idx][1])
            idx += 1
        total += best

    return total
