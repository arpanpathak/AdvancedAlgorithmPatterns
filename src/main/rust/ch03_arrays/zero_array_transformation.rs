impl Solution {
    /// @param nums    target array
    /// @param queries [l, r] decrement ranges
    /// @return        true iff nums can be zeroed
    pub fn is_zero_array(nums: Vec<i32>, queries: Vec<Vec<i32>>) -> bool {
        let n = nums.len();
        let mut diff = vec![0; n + 1];

        for q in &queries {
            diff[q[0] as usize] += 1;
            if (q[1] as usize) + 1 < n { diff[q[1] as usize + 1] -= 1; }
        }

        let mut total = 0;

        for i in 0..n {
            total += diff[i];
            if total < nums[i] { return false; }
        }

        true
    }
}
