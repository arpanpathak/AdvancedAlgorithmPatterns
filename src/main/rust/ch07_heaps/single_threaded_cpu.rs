use std::cmp::Reverse;
use std::collections::BinaryHeap;

impl Solution {
    /// @param tasks tasks[i] = [enqueue_time, processing_time]
    /// @return      order of task indices executed
    pub fn get_order(tasks: Vec<Vec<i32>>) -> Vec<i32> {
        let mut all: Vec<(i64, i64, usize)> = tasks
            .iter()
            .enumerate()
            .map(|(i, t)| (t[0] as i64, t[1] as i64, i))
            .collect();
        all.sort_unstable();

        let mut ready: BinaryHeap<Reverse<(i64, usize)>> = BinaryHeap::new();
        let mut result = Vec::with_capacity(all.len());
        let (mut time, mut i) = (0i64, 0);

        while i < all.len() || !ready.is_empty() {
            while i < all.len() && all[i].0 <= time {
                ready.push(Reverse((all[i].1, all[i].2)));
                i += 1;
            }

            if let Some(Reverse((proc, idx))) = ready.pop() {
                time += proc;
                result.push(idx as i32);
            } else {
                time = all[i].0;
            }
        }

        result
    }
}
