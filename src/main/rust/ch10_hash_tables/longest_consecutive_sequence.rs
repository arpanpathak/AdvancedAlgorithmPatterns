use std::collections::HashSet;

impl Solution {
    /// @param nums unsorted integer array
    /// @return     length of the longest run of consecutive integers
    pub fn longest_consecutive(nums: Vec<i32>) -> i32 {
        let set: HashSet<i32> = nums.iter().map(|&x| x).collect();
        let mut max_length = 0;

        for &x in &nums {
            if set.contains(&(x - 1)) { continue; }   // x is mid-run: skip

            let mut length = 1;

            while set.contains(&(x + length)) {       // extend the run forward
                length += 1;
            }
            max_length = max_length.max(length);
        }

        max_length
    }
}
