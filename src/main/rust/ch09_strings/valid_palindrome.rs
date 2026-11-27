impl Solution {
    /// @param s input string
    /// @return  true iff the alphanumerics mirror ignoring case
    pub fn is_palindrome(s: String) -> bool {
        let chars: Vec<char> = s.chars().collect();
        let (mut left, mut right) = (0usize, chars.len().saturating_sub(1));

        while left < right {
            if !chars[left].is_alphanumeric() { left += 1; }          // skip invalid
            else if !chars[right].is_alphanumeric() { right -= 1; }   // skip invalid
            else if chars[left].to_lowercase().next() != chars[right].to_lowercase().next() {
                return false;                                         // mismatch
            } else {
                left += 1;
                right -= 1;
            }
        }

        true
    }
}
