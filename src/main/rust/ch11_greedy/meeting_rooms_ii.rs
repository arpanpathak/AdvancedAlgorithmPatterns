use std::cmp::Reverse;
use std::collections::BinaryHeap;

impl Solution {
    /// @param intervals intervals[i] = [start, end], half-open
    /// @return          minimum number of rooms needed
    pub fn min_meeting_rooms(mut intervals: Vec<Vec<i32>>) -> i32 {
        intervals.sort_unstable();

        let mut heap: BinaryHeap<Reverse<i32>> = BinaryHeap::new();

        for m in intervals {
            if heap.peek().is_some_and(|&Reverse(earliest_end)| m[0] >= earliest_end) {
                heap.pop();
            }
            heap.push(Reverse(m[1]));
        }
        heap.len() as i32
    }
}
