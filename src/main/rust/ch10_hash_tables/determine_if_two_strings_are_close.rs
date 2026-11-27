use std::collections::HashMap;

impl Solution {
    /// @param word1 first string
    /// @param word2 second string
    /// @return      true iff the strings are close
    pub fn close_strings(word1: String, word2: String) -> bool {
        let mut f1: HashMap<char, i32> = HashMap::new();
        let mut f2: HashMap<char, i32> = HashMap::new();

        for c in word1.chars() { *f1.entry(c).or_insert(0) += 1; }
        for c in word2.chars() { *f2.entry(c).or_insert(0) += 1; }

        if f1.keys().collect::<std::collections::HashSet<_>>()
            != f2.keys().collect::<std::collections::HashSet<_>>() { return false; }

        let mut v1: Vec<i32> = f1.values().map(|&v| v).collect();
        let mut v2: Vec<i32> = f2.values().map(|&v| v).collect();
        v1.sort_unstable();
        v2.sort_unstable();
        v1 == v2
    }
}
