impl Solution {
    /// @param nums every element appears twice except one
    /// @return     the element that appears once
    pub fn single_number(nums: Vec<i32>) -> i32 {
        nums.into_iter().fold(0, |acc, x| acc ^ x) // pairs cancel, singleton survives
    }
}
