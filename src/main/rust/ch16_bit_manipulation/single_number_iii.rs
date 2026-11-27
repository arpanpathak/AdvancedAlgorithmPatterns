impl Solution {
    /// @param nums every element appears twice except two
    /// @return     the two elements that appear once
    pub fn single_number(nums: Vec<i32>) -> Vec<i32> {
        let xor = nums.iter().fold(0, |acc, &x| acc ^ x);  // a xor b

        let lowbit = xor & xor.wrapping_neg();             // rightmost set bit (i32::MIN safe)
        let (mut a, mut b) = (0, 0);

        for &num in &nums {
            if num & lowbit != 0 {
                a ^= num;                                  // group with the bit set
            } else {
                b ^= num;                                  // group without it
            }
        }
        vec![a, b]
    }
}
