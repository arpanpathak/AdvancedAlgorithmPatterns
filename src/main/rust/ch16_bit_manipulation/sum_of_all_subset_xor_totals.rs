impl Solution {
    /// @param nums input array
    /// @return     sum of XOR totals over all subsets
    pub fn subset_xor_sum(nums: Vec<i32>) -> i32 {
        let result = nums.iter().fold(0, |acc, &x| acc | x); // which bits appear at all
        result << (nums.len() - 1)                           // each is set in 2^(n-1) subsets
    }
}
