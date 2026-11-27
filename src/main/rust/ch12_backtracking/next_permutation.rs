impl Solution {
    /// @param nums array to advance to its next permutation (in place)
    pub fn next_permutation(nums: &mut Vec<i32>) {
        let Some(pivot) = (0..nums.len().saturating_sub(1))
            .rposition(|i| nums[i] < nums[i + 1])
        else {
            nums.reverse();
            return;
        };

        let swap_idx = (pivot + 1..nums.len())
            .rfind(|&i| nums[i] > nums[pivot])
            .unwrap_or(pivot + 1);
        nums.swap(pivot, swap_idx);
        nums[pivot + 1..].reverse();
    }
}
