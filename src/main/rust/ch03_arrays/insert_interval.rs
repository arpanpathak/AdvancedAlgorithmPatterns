impl Solution {
    /// @param intervals    the sorted, non-overlapping intervals
    /// @param new_interval the interval to insert
    /// @return             the updated sorted, non-overlapping intervals
    pub fn insert(intervals: Vec<Vec<i32>>, new_interval: Vec<i32>) -> Vec<Vec<i32>> {
        let mut result = Vec::with_capacity(intervals.len() + 1);
        let mut merged = new_interval;
        let mut it = intervals.into_iter().peekable();

        while let Some(iv) = it.next_if(|iv| iv[1] < merged[0]) {
            result.push(iv);
        }

        while let Some(iv) = it.next_if(|iv| iv[0] <= merged[1]) {
            merged[0] = merged[0].min(iv[0]);
            merged[1] = merged[1].max(iv[1]);
        }
        result.push(merged);

        result.extend(it);
        result
    }
}
