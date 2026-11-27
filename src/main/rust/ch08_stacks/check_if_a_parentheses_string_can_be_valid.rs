impl Solution {
    /// @param s      parentheses string
    /// @param locked '1' fixed, '0' flexible
    /// @return       true iff the string can be valid
    pub fn can_be_valid(s: String, locked: String) -> bool {
        let (sb, lb) = (s.as_bytes(), locked.as_bytes());
        if sb.len() % 2 != 0 { return false; }

        let mut open = 0;

        for i in 0..sb.len() {
            if sb[i] == b'(' || (sb[i] == b')' && lb[i] == b'0') { open += 1; }
            else { open -= 1; }

            if open < 0 { return false; }
        }

        let mut close = 0;

        for i in (0..sb.len()).rev() {
            if sb[i] == b')' || (sb[i] == b'(' && lb[i] == b'0') { close += 1; }
            else { close -= 1; }

            if close < 0 { return false; }
        }

        true
    }
}
