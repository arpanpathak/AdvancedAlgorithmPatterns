use std::collections::{HashSet, VecDeque};

impl Solution {
    /// @param begin_word starting word of the chain
    /// @param end_word   target word
    /// @param word_list  dictionary of allowed intermediate words
    /// @return           shortest chain length (words in the sequence), 0 if impossible
    pub fn ladder_length(begin_word: String, end_word: String, word_list: Vec<String>) -> i32 {
        let mut word_set: HashSet<String> = word_list.into_iter().collect();
        if !word_set.contains(&end_word) {
            return 0;
        }

        let mut queue = VecDeque::new();
        queue.push_back((begin_word, 1));

        while let Some((word, level)) = queue.pop_front() {
            let bytes = word.as_bytes();

            for i in 0..bytes.len() {
                for c in b'a'..=b'z' {
                    let mut next = word.clone();
                    unsafe { next.as_bytes_mut()[i] = c; }
                    if next == end_word {
                        return level + 1;
                    }
                    if word_set.remove(&next) {
                        queue.push_back((next, level + 1));
                    }
                }
            }
        }
        0
    }
}
