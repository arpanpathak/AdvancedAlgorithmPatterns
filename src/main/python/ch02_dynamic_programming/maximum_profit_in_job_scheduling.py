def job_scheduling(start_time: list[int], end_time: list[int], profit: list[int]) -> int:
    """
    @param start_time: the start time of each job
    @param end_time:   the end time of each job
    @param profit:     the profit of each job
    @return:           the maximum profit from non-overlapping jobs
    """
    jobs = sorted(zip(start_time, end_time, profit), key=lambda j: j[1])   # sort by end
    n = len(jobs)
    dp = [0] * n
    dp[0] = jobs[0][2]

    def last_non_overlapping(i: int) -> int:
        """
        @param i: the index of the job being scheduled
        @return:  the last index with jobs[idx][1] <= jobs[i][0], or -1
        """
        lo, hi, best = 0, i - 1, -1

        while lo <= hi:
            mid = (lo + hi) // 2
            if jobs[mid][1] <= jobs[i][0]:
                best = mid
                lo = mid + 1
            else:
                hi = mid - 1

        return best

    for i in range(1, n):
        dp[i] = dp[i - 1]                                   # skip job i
        prev = last_non_overlapping(i)
        dp[i] = max(dp[i], jobs[i][2] + (dp[prev] if prev != -1 else 0))

    return dp[-1]
