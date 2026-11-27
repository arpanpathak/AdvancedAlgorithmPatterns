impl Solution {
    /// @param intervals intervals[i] = [start, end], half-open
    /// @return          true iff no two intervals overlap
    pub fn can_attend_meetings(mut intervals: Vec<Vec<i32>>) -> bool {
        intervals.sort_unstable();
        intervals.windows(2).all(|w| w[1][0] >= w[0][1])
    }
}
