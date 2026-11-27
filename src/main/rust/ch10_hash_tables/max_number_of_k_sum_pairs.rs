use std::collections::HashMap;

impl Solution {
    /// @param nums input array
    /// @param k    target sum
    /// @return     max number of pairs
    pub fn max_operations(nums: Vec<i32>, k: i32) -> i32 {
        let mut counts: HashMap<i32, i32> = HashMap::new();
        let mut pairs = 0;

        for num in nums {
            let complement = k - num;
            if counts.get(&complement).map_or(0, |&v| v) > 0 {
                pairs += 1;
                *counts.get_mut(&complement).unwrap() -= 1;    // consume
            } else {
                *counts.entry(num).or_insert(0) += 1;          // stash
            }
        }

        pairs
    }
}
