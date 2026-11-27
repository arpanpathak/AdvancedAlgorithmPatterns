impl Solution {
    /// @param palindrome input palindrome
    /// @return           lexicographically smallest non-palindrome, or ""
    pub fn break_palindrome(palindrome: String) -> String {
        let mut chars: Vec<char> = palindrome.chars().collect();
        if chars.len() <= 1 {
            return String::new();
        }

        let half = chars.len() / 2;
        if let Some(ch) = chars[..half].iter_mut().find(|&&mut c| c != 'a') {
            *ch = 'a';
        } else if let Some(last) = chars.last_mut() {
            *last = 'b';
        }

        chars.into_iter().collect()
    }
}
