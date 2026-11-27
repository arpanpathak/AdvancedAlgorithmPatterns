use std::collections::{HashMap, HashSet};

impl Solution {
    /// @param s        input string
    /// @param word_dict dictionary
    /// @return         all valid segmentations
    pub fn word_break(s: String, word_dict: Vec<String>) -> Vec<String> {
        let set: HashSet<&str> = word_dict.iter().map(|w| w.as_str()).collect();
        let bytes: Vec<char> = s.chars().collect();

        fn solve(bytes: &Vec<char>, set: &HashSet<&str>, start: usize,
                 memo: &mut HashMap<usize, Vec<String>>) -> Vec<String> {
            if let Some(v) = memo.get(&start) { return v.clone(); }
            if start == bytes.len() { return vec![String::new()]; }

            let mut result = Vec::new();
            let mut word = String::new();

            for end in start..bytes.len() {
                word.push(bytes[end]);
                if set.contains(word.as_str()) {
                    for suffix in solve(bytes, set, end + 1, memo) {
                        if suffix.is_empty() { result.push(word.clone()); }
                        else { result.push(format!("{} {}", word, suffix)); }
                    }
                }
            }
            memo.insert(start, result.clone());
            result
        }

        solve(&bytes, &set, 0, &mut HashMap::new())
    }
}
