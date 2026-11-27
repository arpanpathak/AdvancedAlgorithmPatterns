use std::collections::HashMap;

impl Solution {
    /// @param nums input array
    /// @param k    max allowed distance between equal values
    /// @return     true iff some value repeats within distance k
    pub fn contains_nearby_duplicate(nums: Vec<i32>, k: i32) -> bool {
        let mut last: HashMap<i32, usize> = HashMap::new(); // value -> most recent index

        for (i, &num) in nums.iter().enumerate() {
            if last.get(&num).is_some_and(|&prev| i - prev <= k as usize) {
                return true;
            }
            last.insert(num, i);
        }

        false
    }
}
