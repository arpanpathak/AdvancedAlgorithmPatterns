use std::collections::VecDeque;

impl Solution {
    /// @param nums input array
    /// @param k    window size
    /// @return     max of each length-k window
    pub fn max_sliding_window(nums: Vec<i32>, k: i32) -> Vec<i32> {
        let k = k as usize;
        let mut dq: VecDeque<usize> = VecDeque::new();
        let mut result = Vec::with_capacity(nums.len().saturating_sub(k) + 1);

        for (i, &num) in nums.iter().enumerate() {
            if dq.front().is_some_and(|&f| i >= k && f <= i - k) {
                dq.pop_front();
            }

            while dq.back().is_some_and(|&b| nums[b] <= num) {
                dq.pop_back();
            }
            dq.push_back(i);

            if i + 1 >= k {
                result.push(nums[dq[0]]);
            }
        }

        result
    }
}
