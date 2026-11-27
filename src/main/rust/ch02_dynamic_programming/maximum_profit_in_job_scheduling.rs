impl Solution {
    /// @param start_time the start time of each job
    /// @param end_time   the end time of each job
    /// @param profit     the profit of each job
    /// @return           the maximum profit from non-overlapping jobs
    pub fn job_scheduling(start_time: Vec<i32>, end_time: Vec<i32>, profit: Vec<i32>) -> i32 {
        let n = start_time.len();
        let mut jobs: Vec<(i32, i32, i32)> = (0..n)
            .map(|i| (start_time[i], end_time[i], profit[i]))
            .collect();
        jobs.sort_unstable_by_key(|j| j.1);

        let mut dp = vec![0i32; n];
        dp[0] = jobs[0].2;

        for i in 1..n {
            let idx = jobs[..i].partition_point(|j| j.1 <= jobs[i].0);
            let prev = if idx > 0 { dp[idx - 1] } else { 0 };
            dp[i] = dp[i - 1].max(jobs[i].2 + prev);
        }
        dp[n - 1]
    }
}
