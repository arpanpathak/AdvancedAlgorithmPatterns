impl Solution {
    /// @param s haystack string
    /// @param p anagram pattern
    /// @return  start indices of p-anagram windows
    pub fn find_anagrams(s: String, p: String) -> Vec<i32> {
        let (sb, pb) = (s.as_bytes(), p.as_bytes());
        let mut result = Vec::new();
        if sb.len() < pb.len() {
            return result;
        }

        let mut p_count = [0; 26];
        let mut w_count = [0; 26];

        for i in 0..pb.len() {
            p_count[(pb[i] - b'a') as usize] += 1;
            w_count[(sb[i] - b'a') as usize] += 1;
        }

        for i in pb.len()..=sb.len() {
            if p_count == w_count {
                result.push((i - pb.len()) as i32);
            }

            if i < sb.len() {
                w_count[(sb[i] - b'a') as usize] += 1;
                w_count[(sb[i - pb.len()] - b'a') as usize] -= 1;
            }
        }

        result
    }
}
