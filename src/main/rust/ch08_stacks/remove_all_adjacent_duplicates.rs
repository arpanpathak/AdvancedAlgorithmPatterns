impl Solution {
    /// @param s input string
    /// @return  string after removing adjacent equal pairs
    pub fn remove_duplicates(s: String) -> String {
        let mut stack: Vec<char> = Vec::new();

        for ch in s.chars() {
            if stack.last() == Some(&ch) {
                stack.pop();
            } else {
                stack.push(ch);
            }
        }

        stack.into_iter().collect()
    }
}
