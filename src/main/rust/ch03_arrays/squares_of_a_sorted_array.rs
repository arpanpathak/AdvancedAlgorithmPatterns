impl Solution {
    /// @param nums sorted array (may have negatives)
    /// @return     sorted squares
    pub fn sorted_squares(nums: Vec<i32>) -> Vec<i32> {
        if nums.is_empty() {
            return Vec::new();
        }
        let mut result = vec![0; nums.len()];
        let (mut left, mut right) = (0, nums.len() - 1);

        for slot in result.iter_mut().rev() {
            if nums[left].abs() > nums[right].abs() {
                *slot = nums[left] * nums[left];
                left += 1;
            } else {
                *slot = nums[right] * nums[right];
                right = right.saturating_sub(1);
            }
        }

        result
    }
}
