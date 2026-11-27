impl Solution {
    /// @param s input string
    /// @param k window length
    /// @return  max vowels in any k-substring
    pub fn max_vowels(s: String, k: i32) -> i32 {
        let is_vowel = |b: u8| matches!(b, b'a' | b'e' | b'i' | b'o' | b'u');
        let bytes = s.as_bytes();
        let k = k as usize;
        let (mut count, mut best) = (0, 0);

        for (i, &b) in bytes.iter().enumerate() {
            if is_vowel(b) {
                count += 1;
            }
            if i + 1 >= k {
                best = best.max(count);
                if is_vowel(bytes[i + 1 - k]) {
                    count -= 1;
                }
            }
        }

        best
    }
}
