impl Solution {
    /// @param intervals [start, end] pairs
    /// @return          minimum intervals to remove for a non-overlapping set
    pub fn erase_overlap_intervals(mut intervals: Vec<Vec<i32>>) -> i32 {
        if intervals.is_empty() {
            return 0;
        }
        intervals.sort_unstable_by_key(|iv| iv[0]);

        let mut removed = 0;
        let mut prev_end = intervals[0][1];

        for iv in &intervals[1..] {
            if iv[0] < prev_end {
                removed += 1;
                prev_end = prev_end.min(iv[1]);
            } else {
                prev_end = iv[1];
            }
        }

        removed
    }
}
