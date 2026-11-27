impl Solution {
    /// @param s first string
    /// @param t second string
    /// @return  true iff t is an anagram of s
    pub fn is_anagram(s: String, t: String) -> bool {
        if s.len() != t.len() {
            return false;
        }

        let mut count = [0i32; 26];

        for (a, b) in s.bytes().zip(t.bytes()) {
            count[(a - b'a') as usize] += 1;
            count[(b - b'a') as usize] -= 1;
        }

        count.iter().all(|&c| c == 0)
    }
}
