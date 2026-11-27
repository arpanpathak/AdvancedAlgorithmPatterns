use std::collections::{HashMap, HashSet};

impl Solution {
    /// @param arr input array
    /// @return    true iff all frequencies are distinct
    pub fn unique_occurrences(arr: Vec<i32>) -> bool {
        let mut count: HashMap<i32, i32> = HashMap::new();

        for num in arr { *count.entry(num).or_insert(0) += 1; }

        let freqs: HashSet<i32> = count.values().map(|&v| v).collect();
        freqs.len() == count.len()
    }
}
