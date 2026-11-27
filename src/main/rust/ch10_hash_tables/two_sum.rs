use std::collections::HashMap;

impl Solution {
    /// @param nums   array of integers (exactly one solution exists)
    /// @param target desired sum
    /// @return       indices of the two elements summing to target
    pub fn two_sum(nums: Vec<i32>, target: i32) -> Vec<i32> {
        let mut seen = HashMap::with_capacity(nums.len());   // value -> index

        for (i, &num) in nums.iter().enumerate() {
            let complement = target - num;
            if let Some(&j) = seen.get(&complement) {
                return vec![j as i32, i as i32];
            }
            seen.insert(num, i);
        }
        vec![]
    }
}
