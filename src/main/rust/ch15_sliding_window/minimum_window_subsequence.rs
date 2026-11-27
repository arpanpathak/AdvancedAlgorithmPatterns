impl Solution {
    /// @param s1 haystack
    /// @param s2 needle (subsequence)
    /// @return   shortest window or ""
    pub fn min_window(s1: String, s2: String) -> String {
        let (a, b) = (s1.as_bytes(), s2.as_bytes());
        if b.len() > a.len() {
            return String::new();
        }

        let mut best: Option<(usize, usize)> = None;
        let (mut i, mut j) = (0usize, 0usize);

        while i < a.len() {
            if a[i] == b[j] {
                j += 1;
                if j == b.len() {
                    let end = i;
                    let mut back = i;

                    while j > 0 {
                        if a[back] == b[j - 1] {
                            j -= 1;
                        }
                        if j > 0 {
                            back -= 1;
                        }
                    }
                    let len = end - back + 1;
                    if best.map_or(true, |(_, best_len)| len < best_len) {
                        best = Some((back, len));
                    }
                    i = back;
                }
            }
            i += 1;
        }

        best.map_or_else(String::new, |(start, len)| s1[start..start + len].to_string())
    }
}
