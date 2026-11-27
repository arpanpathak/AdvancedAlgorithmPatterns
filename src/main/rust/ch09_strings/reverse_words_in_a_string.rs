impl Solution {
    /// @param s input string with words separated by spaces
    /// @return  the words in reverse order, single-spaced
    pub fn reverse_words(s: String) -> String {
        s.split_whitespace()
            .rev()
            .collect::<Vec<_>>()
            .join(" ")
    }
}
