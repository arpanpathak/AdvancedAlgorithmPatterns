use std::collections::HashSet;

impl Solution {
    /// @param s digit string
    /// @return  count of distinct balanced substrings
    pub fn equal_digit_frequency(s: String) -> i32 {
        let bytes = s.as_bytes();
        let n = bytes.len();
        let mut prefix = vec![[0usize; 10]; n + 1];

        for i in 0..n {
            prefix[i + 1] = prefix[i];
            prefix[i + 1][(bytes[i] - b'0') as usize] += 1;
        }

        let mut unique: HashSet<&str> = HashSet::new();

        for start in 0..n {
            for end in start..n {
                let mut target = None;
                let balanced = (0..10).all(|d| {
                    let count = prefix[end + 1][d] - prefix[start][d];
                    count == 0 || *target.get_or_insert(count) == count
                });
                if balanced && target.is_some() {
                    unique.insert(&s[start..=end]);
                }
            }
        }
        unique.len() as i32
    }
}
