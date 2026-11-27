use std::collections::VecDeque;

impl Solution {
    pub fn longest_subarray(nums: Vec<i32>, limit: i32) -> i32 {
        let mut max_q: VecDeque<i32> = VecDeque::new();
        let mut min_q: VecDeque<i32> = VecDeque::new();

        let mut left = 0usize;
        let mut result = 0usize;

        for (right, &val) in nums.iter().enumerate() {
            while max_q.back().is_some_and(|&back| val > back) {
                max_q.pop_back();
            }
            max_q.push_back(val);

            while min_q.back().is_some_and(|&back| val < back) {
                min_q.pop_back();
            }
            min_q.push_back(val);

            while let (Some(&max_val), Some(&min_val)) = (max_q.front(), min_q.front()) {
                if max_val - min_val <= limit {
                    break;
                }
                if max_val == nums[left] {
                    max_q.pop_front();
                }
                if min_val == nums[left] {
                    min_q.pop_front();
                }
                left += 1;
            }

            result = result.max(right - left + 1);
        }

        result as i32
    }
}
