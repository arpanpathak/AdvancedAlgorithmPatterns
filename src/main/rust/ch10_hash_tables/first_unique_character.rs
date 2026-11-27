use std::collections::HashMap;

impl Solution {
    /// @param s input string
    /// @return  index of the first character that appears exactly once, -1 if none
    pub fn first_uniq_char(s: String) -> i32 {
        let mut count: HashMap<char, i32> = HashMap::new();

        for c in s.chars() {
            *count.entry(c).or_insert(0) += 1;      // frequency map
        }

        for (i, c) in s.chars().enumerate() {
            if count[&c] == 1 {                     // first index with count 1
                return i as i32;
            }
        }
        -1
    }
}
