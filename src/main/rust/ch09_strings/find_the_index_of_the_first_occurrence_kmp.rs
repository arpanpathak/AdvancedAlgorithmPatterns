impl Solution {
    /// @param haystack the string to search in
    /// @param needle   the pattern to find
    /// @return         first index of needle in haystack, or -1
    pub fn str_str(haystack: String, needle: String) -> i32 {
        let (h, n) = (haystack.as_bytes(), needle.as_bytes());
        if n.is_empty() {
            return 0;
        }

        let mut lps = vec![0usize; n.len()];
        let (mut len, mut j) = (0usize, 1usize);

        while j < n.len() {
            if n[j] == n[len] {
                len += 1;
                lps[j] = len;
                j += 1;
            } else if len != 0 {
                len = lps[len - 1];
            } else {
                j += 1;
            }
        }

        let (mut i, mut j) = (0usize, 0usize);

        while i < h.len() {
            if h[i] == n[j] {
                i += 1;
                j += 1;
                if j == n.len() {
                    return (i - j) as i32;
                }
            } else if j > 0 {
                j = lps[j - 1];
            } else {
                i += 1;
            }
        }
        -1
    }
}
