impl Solution {
    /// @param nums input array
    /// @return     sign of the product (1, -1, 0)
    pub fn array_sign(nums: Vec<i32>) -> i32 {
        let negatives = nums.iter().filter(|&&n| n < 0).count();
        if nums.contains(&0) { 0 } else if negatives % 2 == 0 { 1 } else { -1 }
    }
}
