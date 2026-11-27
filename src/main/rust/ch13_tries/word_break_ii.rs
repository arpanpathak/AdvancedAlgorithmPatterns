use std::collections::HashSet;

impl Solution {
    /// @param s        the string to segment
    /// @param word_dict dictionary words
    /// @return         all sentences formed by valid segmentations
    pub fn word_break(s: String, word_dict: Vec<String>) -> Vec<String> {
        let words: HashSet<&str> = word_dict.iter().map(|w| w.as_str()).collect();
        let mut result = Vec::new();
        let mut cur = Vec::new();

        fn backtrack(s: &str, i: usize, words: &HashSet<&str>,
                     cur: &mut Vec<String>, result: &mut Vec<String>) {
            if i == s.len() {
                result.push(cur.join(" "));
                return;
            }

            for j in (i + 1)..=s.len() {
                let prefix = &s[i..j];
                if words.contains(prefix) {
                    cur.push(prefix.to_string());
                    backtrack(s, j, words, cur, result);
                    cur.pop();                          // undo
                }
            }
        }

        backtrack(&s, 0, &words, &mut cur, &mut result);
        result
    }
}
