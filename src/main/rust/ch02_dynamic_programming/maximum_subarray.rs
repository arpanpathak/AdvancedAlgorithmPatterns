impl Solution {
    /// @param nums input array (may be negative)
    /// @return     max sum of a contiguous subarray
    pub fn max_sub_array(nums: Vec<i32>) -> i32 {
        let mut best_ending = nums[0];
        let mut best = nums[0];

        for &num in &nums[1..] {
            best_ending = num.max(best_ending + num);   // carry or restart
            best = best.max(best_ending);
        }

        best
    }
}
