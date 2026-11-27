impl Solution {
    /// @param nums nums[i] = max jump length from index i
    /// @return     minimum number of jumps to reach the last index
    pub fn jump(nums: Vec<i32>) -> i32 {
        let (mut jumps, mut current_end, mut farthest) = (0, 0usize, 0usize);

        for (i, &step) in nums.iter().enumerate().take(nums.len().saturating_sub(1)) {
            farthest = farthest.max(i + step as usize);

            if i == current_end {
                jumps += 1;
                current_end = farthest;
            }
        }

        jumps
    }
}
