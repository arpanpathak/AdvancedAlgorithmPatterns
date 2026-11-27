impl Solution {
    /// @param nums input array
    /// @return     longest nice subarray
    pub fn longest_nice_subarray(nums: Vec<i32>) -> i32 {
        let (mut left, mut mask, mut best) = (0, 0, 0);

        for (right, &num) in nums.iter().enumerate() {
            while mask & num != 0 {
                mask ^= nums[left];
                left += 1;
            }

            mask |= num;
            best = best.max(right - left + 1);
        }
        best as i32
    }
}
