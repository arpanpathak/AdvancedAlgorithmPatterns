use std::collections::HashMap;

impl Solution {
    /// @param nums input array
    /// @param k    modulus
    /// @return     true iff a length >= 2 multiple-of-k subarray exists
    pub fn check_subarray_sum(nums: Vec<i32>, k: i32) -> bool {
        let mut first: HashMap<i32, i32> = HashMap::new();
        first.insert(0, -1);
        let mut sum = 0;

        for (i, &num) in nums.iter().enumerate() {
            sum = (sum + num).rem_euclid(k);

            if let Some(&j) = first.get(&sum) {
                if i as i32 - j >= 2 { return true; }
            } else {
                first.insert(sum, i as i32);
            }
        }

        false
    }
}
