impl Solution {
    /// @param nums the integer array (may contain negatives and zeros)
    /// @return     the maximum product of any contiguous non-empty subarray
    pub fn max_product(nums: Vec<i32>) -> i32 {
        let (mut max_end, mut min_end, mut result) = (nums[0], nums[0], nums[0]);

        for &x in &nums[1..] {
            let new_max = x.max(max_end * x).max(min_end * x);
            let new_min = x.min(max_end * x).min(min_end * x);
            max_end = new_max;
            min_end = new_min;
            result = result.max(max_end);
        }

        result
    }
}
