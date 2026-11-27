use std::collections::VecDeque;

impl Solution {
    /// @param s     the string to match against
    /// @param words candidate words
    /// @return      number of words that are subsequences of s
    pub fn num_matching_subseq(s: String, words: Vec<String>) -> i32 {
        let mut waiting: [VecDeque<(usize, usize)>; 26] = std::array::from_fn(|_| VecDeque::new());

        for (wi, w) in words.iter().enumerate() {
            if let Some(&first) = w.as_bytes().first() {
                waiting[(first - b'a') as usize].push_back((wi, 0));
            }
        }

        let mut count = 0;

        for &c in s.as_bytes() {
            let bucket = std::mem::take(&mut waiting[(c - b'a') as usize]);

            for (wi, ci) in bucket {
                let next_idx = ci + 1;
                if let Some(&next) = words[wi].as_bytes().get(next_idx) {
                    waiting[(next - b'a') as usize].push_back((wi, next_idx));
                } else {
                    count += 1;
                }
            }
        }

        count
    }
}
