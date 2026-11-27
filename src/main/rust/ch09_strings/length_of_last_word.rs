impl Solution {
    /// @param s input string
    /// @return  length of the last word
    pub fn length_of_last_word(s: String) -> i32 {
        s.as_bytes()
            .iter()
            .rev()
            .skip_while(|&&b| b == b' ')
            .take_while(|&&b| b != b' ')
            .count() as i32
    }
}
