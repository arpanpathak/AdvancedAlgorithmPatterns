impl Solution {
    /// @param s input string
    /// @return  true iff a valid number
    pub fn is_number(s: String) -> bool {
        let bytes = s.trim().as_bytes();
        let (mut has_num, mut has_dot, mut has_e, mut digits_after_e) =
            (false, false, false, false);

        for (i, &b) in bytes.iter().enumerate() {
            match b {
                b'0'..=b'9' => {
                    has_num = true;
                    digits_after_e = true;
                }
                b'.' => {
                    if has_dot || has_e {
                        return false;
                    }
                    has_dot = true;
                }
                b'e' | b'E' => {
                    if has_e || !has_num {
                        return false;
                    }
                    has_e = true;
                    digits_after_e = false;
                }
                b'+' | b'-' => {
                    if i > 0 && !matches!(bytes[i - 1], b'e' | b'E') {
                        return false;
                    }
                }
                _ => return false,
            }
        }
        has_num && digits_after_e
    }
}
