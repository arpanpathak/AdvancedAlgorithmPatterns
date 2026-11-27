use std::collections::HashSet;

impl Solution {
    /// @param nums array with one duplicate
    /// @return     [duplicate, missing]
    pub fn find_error_nums(nums: Vec<i32>) -> Vec<i32> {
        let n = nums.len() as i64;
        let mut seen = HashSet::with_capacity(nums.len());
        let mut duplicate = -1;
        let mut actual_sum = 0_i64;

        for &num in &nums {
            if !seen.insert(num) {
                duplicate = num;
            }
            actual_sum += num as i64;
        }

        let expected = n * (n + 1) / 2;
        let missing = expected - (actual_sum - duplicate as i64);
        vec![duplicate, missing as i32]
    }
}
