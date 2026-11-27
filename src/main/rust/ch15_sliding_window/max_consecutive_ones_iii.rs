impl Solution {
    /// @param nums binary array
    /// @param k    flips allowed
    /// @return     longest subarray with at most k zeros
    pub fn longest_ones(nums: Vec<i32>, k: i32) -> i32 {
        let mut left = 0usize;
        let mut budget = k;

        for &num in &nums {
            if num == 0 {
                budget -= 1;
            }
            if budget < 0 {
                budget += 1 - nums[left];
                left += 1;
            }
        }
        (nums.len() - left) as i32
    }
}
