impl Solution {
    /// @param nums array to rotate (in place)
    /// @param k    steps to rotate right
    pub fn rotate(nums: &mut Vec<i32>, k: i32) {
        let n = nums.len();
        let k = (k as usize) % n;           // effective shift

        nums.reverse();
        nums[..k].reverse();
        nums[k..].reverse();
    }
}
