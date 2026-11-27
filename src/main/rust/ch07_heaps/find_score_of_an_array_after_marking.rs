use std::cmp::Reverse;
use std::collections::BinaryHeap;

impl Solution {
    /// @param nums input array
    /// @return     the final score
    pub fn find_score(nums: Vec<i32>) -> i64 {
        let n = nums.len();
        let mut marked = vec![false; n];
        let mut heap: BinaryHeap<Reverse<(i32, usize)>> = nums
            .iter()
            .enumerate()
            .map(|(i, &v)| Reverse((v, i)))
            .collect();

        let mut score = 0i64;

        while let Some(Reverse((value, idx))) = heap.pop() {
            if marked[idx] {
                continue;
            }
            score += value as i64;
            marked[idx] = true;
            if idx > 0 {
                marked[idx - 1] = true;
            }
            if idx + 1 < n {
                marked[idx + 1] = true;
            }
        }

        score
    }
}
