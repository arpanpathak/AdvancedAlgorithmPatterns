impl Solution {
    /// @param word input word
    /// @return     true iff capitalization is correct
    pub fn detect_capital_use(word: String) -> bool {
        let caps = word.chars().filter(|c| c.is_uppercase()).count();

        caps == word.len()
            || caps == 0
            || (caps == 1 && word.chars().next().is_some_and(char::is_uppercase))
    }
}
