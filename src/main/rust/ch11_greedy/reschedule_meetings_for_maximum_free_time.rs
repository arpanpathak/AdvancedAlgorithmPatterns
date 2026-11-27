impl Solution {
    /// @param event_time day length
    /// @param k          movable meetings
    /// @param start_time meeting starts
    /// @param end_time   meeting ends
    /// @return           max contiguous free time
    pub fn max_free_time(event_time: i32, k: usize, start_time: Vec<i32>, end_time: Vec<i32>) -> i32 {
        let n = start_time.len();
        let mut gaps = Vec::with_capacity(n + 1);

        gaps.push(start_time[0]);

        for i in 1..n {
            gaps.push(start_time[i] - end_time[i - 1]);
        }
        gaps.push(event_time - end_time[n - 1]);

        let mut window: i32 = gaps[..=k].iter().sum();
        let mut best = window;

        for i in (k + 1)..gaps.len() {
            window += gaps[i] - gaps[i - k - 1];
            best = best.max(window);
        }

        best
    }
}
