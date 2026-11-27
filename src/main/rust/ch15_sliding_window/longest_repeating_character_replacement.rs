impl Solution {
    /// @param s input string (uppercase letters)
    /// @param k replacements allowed
    /// @return  longest substring that can be made uniform with <= k replacements
    pub fn character_replacement(s: String, k: i32) -> i32 {
        let bytes = s.as_bytes();
        let mut count = [0i32; 26];
        let (mut left, mut max_count, mut best) = (0usize, 0, 0);

        for right in 0..bytes.len() {
            let c = (bytes[right] - b'A') as usize;
            count[c] += 1;
            max_count = max_count.max(count[c]);

            if (right - left + 1) as i32 - max_count > k {
                count[(bytes[left] - b'A') as usize] -= 1;
                left += 1;
            }
            best = best.max((right - left + 1) as i32);
        }

        best
    }
}
