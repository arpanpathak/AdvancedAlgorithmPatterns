use std::collections::HashMap;

impl Solution {
    /// @param s input string
    /// @return  length of the longest substring with no repeated characters
    pub fn length_of_longest_substring(s: String) -> i32 {
        let mut last_seen = HashMap::<char, usize>::new();
        let mut left: usize = 0;
        let mut best: usize = 0;

        for (right, ch) in s.chars().enumerate() {
            if let Some(previous) = last_seen.insert(ch, right) {
                left = left.max(previous + 1);
            }

            best = best.max(right - left + 1);
        }

        best as i32
    }
}
