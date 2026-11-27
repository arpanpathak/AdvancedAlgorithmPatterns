impl Solution {
    /// @param intervals the intervals to merge, each [start, end] inclusive
    /// @return          the merged non-overlapping intervals
    pub fn merge(mut intervals: Vec<Vec<i32>>) -> Vec<Vec<i32>> {
        intervals.sort_unstable_by_key(|interval| interval[0]);

        let mut merged = Vec::<Vec<i32>>::new();

        for interval in intervals {
            if let Some(last) = merged.last_mut()
                && interval[0] <= last[1]
            {
                last[1] = last[1].max(interval[1]);
                continue;
            }

            merged.push(interval);
        }

        merged
    }
}
