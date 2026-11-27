impl Solution {
    /// @param nums input array
    /// @return     max (nums[i] - nums[j]) * nums[k]
    pub fn maximum_triplet_value(nums: Vec<i32>) -> i64 {
        let (mut best, mut max_value, mut max_diff) = (0i64, 0i64, 0i64);

        for x in nums {
            let val = x as i64;
            best = best.max(max_diff * val);
            max_diff = max_diff.max(max_value - val);
            max_value = max_value.max(val);
        }

        best
    }
}
