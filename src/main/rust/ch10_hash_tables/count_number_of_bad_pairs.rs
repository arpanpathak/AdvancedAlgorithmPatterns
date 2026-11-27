use std::collections::HashMap;

impl Solution {
    pub fn count_bad_pairs(nums: Vec<i32>) -> i64 {
        let mut freq: HashMap<i32, i64> = HashMap::with_capacity(nums.len());
        let mut good_pairs: i64 = 0;

        for (i, &val) in nums.iter().enumerate() {
            let key = val - i as i32;
            let entry = freq.entry(key).or_insert(0);
            good_pairs += *entry;
            *entry += 1;
        }

        let n = nums.len() as i64;
        let total_pairs = n * (n - 1) / 2;
        total_pairs - good_pairs
    }
}
