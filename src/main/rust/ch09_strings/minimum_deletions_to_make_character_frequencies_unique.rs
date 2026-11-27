use std::collections::HashSet;

impl Solution {
    pub fn min_deletions(s: String) -> i32 {
        let mut freq = [0i32; 26];

        for b in s.bytes() {
            freq[(b - b'a') as usize] += 1;
        }

        let mut seen = HashSet::with_capacity(26);
        let mut deletions = 0;

        for &f in &freq {
            let mut current_freq = f;

            while current_freq > 0 && !seen.insert(current_freq) {
                current_freq -= 1;
                deletions += 1;
            }
        }

        deletions
    }
}
