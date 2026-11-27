impl Solution {
    /// @param nums input array
    /// @return     true iff sorted and rotated
    pub fn check(nums: Vec<i32>) -> bool {
        let n = nums.len();
        (0..n).filter(|&i| nums[i] > nums[(i + 1) % n]).count() <= 1
    }
}
