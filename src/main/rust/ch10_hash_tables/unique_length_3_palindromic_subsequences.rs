use std::collections::HashSet;

impl Solution {
    /// @param s input string
    /// @return  count of distinct length-3 palindromes
    pub fn count_palindromic_subsequence(s: String) -> i32 {
        let bytes = s.as_bytes();
        let mut first = [None; 26];
        let mut last = [0; 26];

        for (i, &b) in bytes.iter().enumerate() {
            let idx = (b - b'a') as usize;
            first[idx].get_or_insert(i);
            last[idx] = i;
        }

        let mut count = 0;

        for c in 0..26 {
            let Some(f) = first[c] else { continue };
            let l = last[c];
            if l > f + 1 {
                count += bytes[f + 1..l].iter().collect::<HashSet<_>>().len();
            }
        }
        count as i32
    }
}
