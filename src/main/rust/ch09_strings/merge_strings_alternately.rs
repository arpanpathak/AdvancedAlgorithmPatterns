impl Solution {
    /// @param word1 first string
    /// @param word2 second string
    /// @return      alternating merge
    pub fn merge_alternately(word1: String, word2: String) -> String {
        let (b1, b2) = (word1.as_bytes(), word2.as_bytes());
        let mut result = String::with_capacity(b1.len() + b2.len());

        for i in 0..b1.len().max(b2.len()) {
            if let Some(&c) = b1.get(i) {
                result.push(c as char);
            }
            if let Some(&c) = b2.get(i) {
                result.push(c as char);
            }
        }

        result
    }
}
