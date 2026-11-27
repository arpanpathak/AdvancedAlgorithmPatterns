use std::collections::{HashMap, HashSet};

impl Solution {
    /// @param arr input array
    /// @return    true iff every frequency occurs exactly once
    pub fn unique_occurrences(arr: Vec<i32>) -> bool {
        let mut count = HashMap::new();

        for num in arr {
            *count.entry(num).or_insert(0) += 1;
        }

        let freq: HashSet<i32> = count.values().map(|&v| v).collect();
        freq.len() == count.len()
    }
}
