impl Solution {
    /// @param s1 the pattern (letters to match)
    /// @param s2 the string to search
    /// @return   true iff s2 has a window that is a permutation of s1
    pub fn check_inclusion(s1: String, s2: String) -> bool {
        let (b1, b2) = (s1.as_bytes(), s2.as_bytes());
        if b2.len() < b1.len() {
            return false;
        }

        let (mut target, mut window) = ([0i32; 26], [0i32; 26]);

        for &b in b1 {
            target[(b - b'a') as usize] += 1;
        }

        for (i, &b) in b2.iter().enumerate() {
            window[(b - b'a') as usize] += 1;
            if i >= b1.len() {
                window[(b2[i - b1.len()] - b'a') as usize] -= 1;
            }
            if window == target {
                return true;
            }
        }

        false
    }
}
