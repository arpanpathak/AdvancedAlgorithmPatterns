impl Solution {
    /// @param s input string
    /// @return  a longest palindromic substring
    pub fn longest_palindrome(s: String) -> String {
        let bytes = s.as_bytes();
        let expand = |mut l: isize, mut r: isize| -> (usize, usize) {
            while l >= 0 && (r as usize) < bytes.len() && bytes[l as usize] == bytes[r as usize] {
                l -= 1;
                r += 1;
            }
            ((l + 1) as usize, (r - l - 1) as usize)
        };

        let (mut start, mut max_len) = (0, 0);

        for i in 0..bytes.len() as isize {
            for (l, len) in [expand(i, i), expand(i, i + 1)] {
                if len > max_len {
                    start = l;
                    max_len = len;
                }
            }
        }
        s[start..start + max_len].to_string()
    }
}
