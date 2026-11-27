use std::collections::HashSet;

impl Solution {
    pub fn arithmetic_triplets(nums: Vec<i32>, diff: i32) -> i32 {
        let seen: HashSet<i32> = nums.iter().map(|&x| x).collect();
        let mut count = 0;

        for &x in &nums {
            if seen.contains(&(x - diff)) && seen.contains(&(x - 2 * diff)) {
                count += 1;
            }
        }

        count
    }
}
