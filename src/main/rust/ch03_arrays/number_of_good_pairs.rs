use std::collections::HashMap;

impl Solution {
    /// @param nums input array
    /// @return     number of equal pairs
    pub fn num_identical_pairs(nums: Vec<i32>) -> i32 {
        let mut counts: HashMap<i32, i32> = HashMap::new();
        let mut pairs = 0;

        for num in nums {
            let c = counts.entry(num).or_insert(0);
            pairs += *c;
            *c += 1;
        }

        pairs
    }
}
